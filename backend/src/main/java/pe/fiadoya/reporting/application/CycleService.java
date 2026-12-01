package pe.fiadoya.reporting.application;

import java.time.*;
import java.util.*;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;
import pe.fiadoya.accounts.application.CreditService;
import pe.fiadoya.finance.domain.FinanceEngine;
import pe.fiadoya.sales.application.SalesService;
import pe.fiadoya.shared.application.OperationalClock;
import pe.fiadoya.shared.infrastructure.*;
import pe.fiadoya.shared.infrastructure.Model.*;

@Service
public class CycleService {
  private final Data data;
  private final OperationalClock clock;
  private final SalesService sales;
  private final CreditService credit;

  public CycleService(Data data, OperationalClock clock, SalesService sales, CreditService credit) {
    this.data = data;
    this.clock = clock;
    this.sales = sales;
    this.credit = credit;
  }

  public record Closure(BillingCycle cycle, String customerName, String currency) {}

  public record Status(int accountCount, LocalDateTime nextCutoff, List<Closure> closures) {}

  @Transactional(readOnly = true)
  public Status status(Long storeId, LocalDateTime asOf) {
    var accounts = data.list(Account.class, "where e.storeId=?1", storeId);
    Map<Long, String> customerNames = new HashMap<>();
    for (Customer customer : data.list(Customer.class, "where e.storeId=?1", storeId))
      customerNames.put(customer.id, (customer.firstName + " " + customer.lastName).strip());
    Map<Long, String> names = new HashMap<>();
    Map<Long, String> currencies = new HashMap<>();
    LocalDateTime next = null;
    for (Account account : accounts) {
      names.put(account.id, customerNames.getOrDefault(account.customerId, "Cliente sin nombre"));
      currencies.put(account.id, account.currency);
      var terms = credit.latest(account.id);
      YearMonth month = YearMonth.from(asOf);
      LocalDateTime cutoff = FinanceEngine.day(month, terms.cutoffDay).atTime(terms.cutoffTime);
      if (!cutoff.isAfter(asOf))
        cutoff = FinanceEngine.day(month.plusMonths(1), terms.cutoffDay).atTime(terms.cutoffTime);
      if (next == null || cutoff.isBefore(next)) next = cutoff;
    }
    var closures =
        data
            .list(
                BillingCycle.class, "where e.storeId=?1 order by e.cutoff desc,e.id desc", storeId)
            .stream()
            .map(
                cycle ->
                    new Closure(
                        cycle,
                        names.getOrDefault(cycle.accountId, "Cliente sin nombre"),
                        currencies.get(cycle.accountId)))
            .toList();
    return new Status(accounts.size(), next, closures);
  }

  @Transactional
  public int close(Long storeId, LocalDateTime asOf) {
    if (data.lock(Store.class, storeId).reviewSuspended()) return 0;
    int count = 0;
    for (Account account : data.list(Account.class, "where e.storeId=?1 order by e.id", storeId)) {
      data.lock(Account.class, account.id);
      Set<LocalDateTime> cuts = new TreeSet<>();
      List<Purchase> accountPurchases =
          data.list(Purchase.class, "where e.accountId=?1 order by e.purchasedAt,e.id", account.id);
      for (Purchase purchase : accountPurchases)
        if (!purchase.cutoff.isAfter(asOf)) cuts.add(purchase.cutoff);
      var terms = credit.terms(credit.latest(account.id));
      // Every elapsed month needs a statement, even when it contains only installments
      // from an older purchase and no new sales.
      if (!cuts.isEmpty()) {
        YearMonth firstMonth = YearMonth.from(cuts.iterator().next());
        for (YearMonth month = firstMonth;
            !month.isAfter(YearMonth.from(asOf));
            month = month.plusMonths(1)) {
          LocalDateTime monthlyCutoff =
              FinanceEngine.day(month, terms.cutoffDay()).atTime(terms.cutoffTime());
          if (!monthlyCutoff.isAfter(asOf)) cuts.add(monthlyCutoff);
        }
      }
      LocalDateTime current =
          FinanceEngine.day(YearMonth.from(asOf), terms.cutoffDay()).atTime(terms.cutoffTime());
      if (!current.isAfter(asOf)) cuts.add(current);
      for (LocalDateTime cutoff : cuts)
        if (data.first(
                BillingCycle.class, "where e.accountId=?1 and e.cutoff=?2", account.id, cutoff)
            .isEmpty()) {
          LocalDate nextCutoff =
              FinanceEngine.day(YearMonth.from(cutoff).plusMonths(1), terms.cutoffDay());
          var obligations =
              data
                  .list(
                      Obligation.class, "where e.accountId=?1 order by e.dueDate,e.id", account.id)
                  .stream()
                  .filter(
                      obligation ->
                          !obligation.dueDate.isBefore(cutoff.toLocalDate())
                              && obligation.dueDate.isBefore(nextCutoff))
                  .toList();
          Set<Long> purchaseIds = new HashSet<>();
          obligations.forEach(obligation -> purchaseIds.add(obligation.purchaseId));
          var purchases =
              accountPurchases.stream()
                  .filter(
                      purchase ->
                          purchase.cutoff.equals(cutoff) || purchaseIds.contains(purchase.id))
                  .toList();
          BillingCycle cycle = new BillingCycle();
          cycle.storeId = storeId;
          cycle.accountId = account.id;
          cycle.cutoff = cutoff;
          cycle.generatedAt = Instant.now();
          cycle.snapshotJson =
              sales.serialize(Map.of("purchases", purchases, "obligations", obligations));
          data.save(cycle);
          count++;
        }
    }
    return count;
  }
}
