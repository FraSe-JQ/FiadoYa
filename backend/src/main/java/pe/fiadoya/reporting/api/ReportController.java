package pe.fiadoya.reporting.api;

import com.fasterxml.jackson.annotation.JsonUnwrapped;
import jakarta.validation.constraints.*;
import java.math.BigDecimal;
import java.time.*;
import java.util.*;
import org.springframework.transaction.annotation.Transactional;
import org.springframework.web.bind.annotation.*;
import pe.fiadoya.finance.domain.FinanceEngine;
import pe.fiadoya.iam.application.Access;
import pe.fiadoya.reporting.application.CycleService;
import pe.fiadoya.reporting.domain.EffectiveYieldCalculator;
import pe.fiadoya.shared.application.OperationalClock;
import pe.fiadoya.shared.infrastructure.*;
import pe.fiadoya.shared.infrastructure.Model.*;

@RestController
@RequestMapping("/api")
@Transactional
public class ReportController {
  private final Data data;
  private final Access access;
  private final OperationalClock clock;
  private final CycleService cycles;

  public ReportController(Data data, Access access, OperationalClock clock, CycleService cycles) {
    this.data = data;
    this.access = access;
    this.clock = clock;
    this.cycles = cycles;
  }

  @PostMapping("/stores/{storeId}/cycles/close")
  public Object close(@PathVariable Long storeId) {
    access.store(storeId, true);
    LocalDateTime asOf = clock.now();
    return Map.of("generated", cycles.close(storeId, asOf), "status", cycles.status(storeId, asOf));
  }

  @GetMapping("/stores/{storeId}/cycles")
  public CycleService.Status cycles(@PathVariable Long storeId) {
    access.store(storeId, true);
    return cycles.status(storeId, clock.now());
  }

  public record AuditEntry(@JsonUnwrapped Audit audit, String actorName) {}

  @GetMapping("/stores/{storeId}/audit")
  public Object audit(@PathVariable Long storeId) {
    Store store = access.store(storeId, true);
    boolean canReadReview = access.platform() || access.user().id.equals(store.applicantId);
    var events =
        data.list(
            Audit.class,
            canReadReview
                ? "where e.storeId=?1 order by e.id desc"
                : "where e.storeId=?1 and e.reviewRevision is null order by e.id desc",
            storeId);
    Set<Long> actors = new HashSet<>();
    for (Audit event : events) if (event.actorId != null) actors.add(event.actorId);
    Map<Long, String> names = new HashMap<>();
    if (!actors.isEmpty())
      for (User actor : data.list(User.class, "where e.id in ?1", actors))
        names.put(
            actor.id,
            actor.name == null || actor.name.isBlank() ? "Usuario sin nombre" : actor.name);
    return events.stream()
        .map(
            event -> new AuditEntry(event, names.getOrDefault(event.actorId, "Usuario sin nombre")))
        .toList();
  }

  @GetMapping("/stores/{storeId}/purchases/{id}/yield")
  public Object yield(@PathVariable Long storeId, @PathVariable Long id) {
    Purchase purchase = data.get(Purchase.class, id);
    access.account(storeId, purchase.accountId, false);
    if (!purchase.storeId.equals(storeId))
      throw new org.springframework.security.access.AccessDeniedException("Compra ajena");
    var flows =
        data.list(Obligation.class, "where e.purchaseId=?1 order by e.number", id).stream()
            .map(o -> new EffectiveYieldCalculator.Flow(o.dueDate, o.amount))
            .toList();
    LocalDate origin = purchase.purchasedAt.toLocalDate();
    List<CashFlow> cashFlows = new ArrayList<>();
    cashFlows.add(new CashFlow(origin, 0, purchase.financed.negate()));
    for (var flow : flows) {
      cashFlows.add(
          new CashFlow(flow.date(), FinanceEngine.days(origin, flow.date()), flow.amount()));
    }
    BigDecimal contracted =
        flows.stream()
            .map(EffectiveYieldCalculator.Flow::amount)
            .reduce(BigDecimal.ZERO, BigDecimal::add);
    var calculator = new EffectiveYieldCalculator();
    BigDecimal annualYield = calculator.annualYield(purchase.financed, origin, flows);
    int termDays = cashFlows.getLast().elapsedDays();
    return Map.of(
        "annualEffectiveYield",
        annualYield,
        "periodEffectiveYield",
        calculator.periodYield(annualYield, termDays),
        "flows",
        flows,
        "cashFlows",
        cashFlows,
        "termDays",
        termDays,
        "graceDays",
        purchase.mode.equals("INSTALLMENTS") ? FinanceEngine.days(origin, purchase.periodZero) : 0,
        "contractedReceipts",
        contracted,
        "contractedInterest",
        contracted.subtract(purchase.financed),
        "description",
        "Rendimiento contractual del financiamiento; excluye costos, mora y rentabilidad global");
  }

  public record CashFlow(LocalDate date, int elapsedDays, BigDecimal amount) {}

  @GetMapping(value = "/stores/{storeId}/accounts/{id}/export.csv", produces = "text/csv")
  public org.springframework.http.ResponseEntity<String> csv(
      @PathVariable Long storeId, @PathVariable Long id) {
    access.account(storeId, id, false);
    StringBuilder csv =
        new StringBuilder("numero,vencimiento,capital,compensatorio,total,estado\r\n");
    for (Obligation obligation :
        data.list(Obligation.class, "where e.accountId=?1 order by e.dueDate,e.id", id))
      csv.append(obligation.number)
          .append(',')
          .append(obligation.dueDate)
          .append(',')
          .append(obligation.principal)
          .append(',')
          .append(obligation.interest)
          .append(',')
          .append(obligation.amount)
          .append(',')
          .append(obligation.paid ? "PAGADA" : "PENDIENTE")
          .append("\r\n");
    return org.springframework.http.ResponseEntity.ok()
        .header("Content-Disposition", "attachment; filename=cuenta-" + id + ".csv")
        .body(csv.toString());
  }
}
