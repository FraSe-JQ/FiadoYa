package pe.fiadoya.accounts.api;

import java.math.*;
import java.util.*;
import org.springframework.transaction.annotation.Transactional;
import org.springframework.web.bind.annotation.*;
import pe.fiadoya.accounts.application.AccountAnalysis;
import pe.fiadoya.accounts.application.CreditService;
import pe.fiadoya.iam.application.Access;
import pe.fiadoya.payments.application.PaymentService;
import pe.fiadoya.sales.application.SalesService;
import pe.fiadoya.shared.application.OperationalClock;
import pe.fiadoya.shared.infrastructure.*;
import pe.fiadoya.shared.infrastructure.Model.*;

@RestController
@RequestMapping("/api/stores/{storeId}")
@Transactional
public class AccountController {
  private final Data data;
  private final Access access;
  private final SalesService sales;
  private final PaymentService payments;
  private final CreditService credit;
  private final OperationalClock clock;

  public AccountController(
      Data data,
      Access access,
      SalesService sales,
      PaymentService payments,
      CreditService credit,
      OperationalClock clock) {
    this.data = data;
    this.access = access;
    this.sales = sales;
    this.payments = payments;
    this.credit = credit;
    this.clock = clock;
  }

  @GetMapping("/accounts/{id}")
  public Object account(@PathVariable Long storeId, @PathVariable Long id) {
    Account account = access.account(storeId, id, false);
    var terms = credit.terms(credit.latest(id));
    var obligations =
        data.list(Obligation.class, "where e.accountId=?1 order by e.dueDate,e.id", id);
    var purchases =
        data.list(Purchase.class, "where e.accountId=?1 order by e.purchasedAt,e.id", id);
    var asOf = clock.now().toLocalDate();
    var obligationsByPurchase =
        obligations.stream().collect(java.util.stream.Collectors.groupingBy(o -> o.purchaseId));
    var purchaseBalances =
        purchases.stream()
            .map(
                p ->
                    AccountAnalysis.purchase(
                        p,
                        sales.snapshot(p),
                        obligationsByPurchase.getOrDefault(p.id, List.of()),
                        asOf))
            .toList();
    var liquidation = payments.quote(storeId, id, asOf);
    BigDecimal accruedInterest =
        purchaseBalances.stream()
            .map(AccountAnalysis.PurchaseBalance::accruedInterest)
            .reduce(BigDecimal.ZERO, BigDecimal::add);
    BigDecimal interest =
        purchaseBalances.stream()
            .map(AccountAnalysis.PurchaseBalance::scheduledInterest)
            .reduce(BigDecimal.ZERO, BigDecimal::add);
    BigDecimal penalty = liquidation.penalty();
    BigDecimal overdue =
        liquidation.obligations().stream()
            .filter(due -> due.obligation().dueDate.isBefore(asOf))
            .map(PaymentService.Due::total)
            .reduce(BigDecimal.ZERO, BigDecimal::add);
    Map<String, Object> result = new LinkedHashMap<>();
    result.put("account", account);
    result.put("customer", data.get(Customer.class, account.customerId));
    result.put("terms", terms);
    result.put("available", terms.creditLimit().subtract(account.used));
    result.put("interest", interest);
    result.put("asOf", asOf);
    result.put("currentTem", terms.compensatory().effective(30));
    result.put("accruedInterest", accruedInterest);
    result.put("futureInterest", interest.subtract(accruedInterest));
    result.put("projectedDebt", account.used.add(interest).add(penalty));
    result.put("futureDebt", account.used.add(interest).add(penalty).subtract(liquidation.total()));
    result.put("liquidation", liquidation);
    result.put("purchaseBalances", purchaseBalances);
    result.put("penalty", penalty);
    result.put("overdue", overdue);
    result.put("obligations", obligations);
    result.put("purchases", purchases);
    result.put(
        "payments", data.list(Payment.class, "where e.accountId=?1 order by e.paidAt,e.id", id));
    result.put(
        "cycles", data.list(BillingCycle.class, "where e.accountId=?1 order by e.cutoff desc", id));
    return result;
  }
}
