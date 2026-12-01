package pe.fiadoya.accounts.application;

import static pe.fiadoya.finance.domain.FinanceEngine.*;

import java.math.BigDecimal;
import java.time.LocalDate;
import java.util.List;
import pe.fiadoya.shared.infrastructure.Model.Obligation;
import pe.fiadoya.shared.infrastructure.Model.Purchase;

public final class AccountAnalysis {
  private AccountAnalysis() {}

  public record PurchaseBalance(
      Long purchaseId,
      Terms terms,
      BigDecimal tem,
      int graceDays,
      int amortizationDays,
      BigDecimal remainingCapital,
      BigDecimal scheduledInterest,
      BigDecimal accruedInterest,
      BigDecimal accruedGrace,
      BigDecimal total,
      long paidCount) {}

  public static PurchaseBalance purchase(
      Purchase purchase, Terms terms, List<Obligation> rows, LocalDate asOf) {
    LocalDate purchaseDate = purchase.purchasedAt.toLocalDate();
    boolean installments = "INSTALLMENTS".equals(purchase.mode);
    LocalDate start = installments ? purchase.periodZero : purchaseDate;
    BigDecimal capital = BigDecimal.ZERO, scheduled = BigDecimal.ZERO;
    BigDecimal accrued = BigDecimal.ZERO, total = BigDecimal.ZERO;
    long paidCount = 0;
    for (Obligation row : rows) {
      total = total.add(row.amount);
      if (row.paid) {
        paidCount++;
      } else {
        capital = capital.add(row.principal);
        scheduled = scheduled.add(row.interest);
        accrued =
            accrued.add(
                accrue(
                    row.opening,
                    row.interest,
                    terms.compensatory(),
                    start,
                    row.dueDate,
                    asOf,
                    installments ? 30 : Integer.MAX_VALUE));
      }
      start = row.dueDate;
    }
    BigDecimal earnedGrace =
        installments
            ? accrue(
                purchase.financed,
                purchase.graceInterest,
                terms.compensatory(),
                purchaseDate,
                purchase.periodZero,
                asOf,
                Integer.MAX_VALUE)
            : BigDecimal.ZERO;
    return new PurchaseBalance(
        purchase.id,
        terms,
        terms.compensatory().effective(30),
        days(purchaseDate, purchase.periodZero),
        installments ? rows.size() * 30 : 0,
        capital,
        scheduled,
        accrued,
        earnedGrace,
        total,
        paidCount);
  }

  private static BigDecimal accrue(
      BigDecimal opening,
      BigDecimal scheduled,
      Rate rate,
      LocalDate start,
      LocalDate end,
      LocalDate asOf,
      int maximumDays) {
    if (asOf.isBefore(start) || scheduled.signum() == 0) return BigDecimal.ZERO;
    if (!asOf.isBefore(end)) return scheduled;
    int elapsed = Math.min(maximumDays, Math.max(0, days(start, asOf)));
    return money(opening.multiply(rate.effective(elapsed), MC)).min(scheduled);
  }
}
