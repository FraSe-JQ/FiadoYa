package pe.fiadoya.stores.api;

import com.fasterxml.jackson.core.JsonProcessingException;
import com.fasterxml.jackson.databind.ObjectMapper;
import jakarta.validation.Valid;
import jakarta.validation.constraints.*;
import java.nio.charset.StandardCharsets;
import java.security.MessageDigest;
import java.security.NoSuchAlgorithmException;
import java.text.Normalizer;
import java.util.*;
import org.springframework.security.access.AccessDeniedException;
import org.springframework.transaction.annotation.Transactional;
import org.springframework.web.bind.annotation.*;
import pe.fiadoya.iam.application.Access;
import pe.fiadoya.shared.api.Errors.Conflict;
import pe.fiadoya.shared.infrastructure.*;
import pe.fiadoya.shared.infrastructure.Model.*;

@RestController
@RequestMapping("/api")
@Transactional
public class StoreController {
  private final Data data;
  private final Access access;
  private final ObjectMapper json;

  public StoreController(Data data, Access access, ObjectMapper json) {
    this.data = data;
    this.access = access;
    this.json = json;
  }

  public record StoreInput(
      @NotBlank @Size(max = 150) String name,
      @NotBlank @Size(max = 100) String businessType,
      @Size(max = 250) String address,
      @Pattern(regexp = "[+0-9 ()-]{0,25}") String phone,
      boolean active) {}

  public record ReviewInput(
      @NotNull StoreReviewStatus status,
      @NotNull @Min(1) Integer revision,
      @Size(max = 1000) String reason) {}

  public record StoreSummary(
      Long id, String name, String businessType, String address, String phone, boolean active) {}

  @GetMapping("/stores")
  public Object stores() {
    return data.list(Store.class, "").stream()
        .filter(
            s -> {
              try {
                return !access.store(s.id, false).reviewSuspended();
              } catch (AccessDeniedException e) {
                return false;
              }
            })
        .map(
            s ->
                access.platform() || access.user().id.equals(s.applicantId)
                    ? s
                    : new StoreSummary(s.id, s.name, s.businessType, s.address, s.phone, s.active))
        .toList();
  }

  @GetMapping("/store-registrations")
  public List<Store> registrations() {
    return access.platform()
        ? data.list(Store.class, "where e.applicantId is not null order by e.id desc")
        : data.list(Store.class, "where e.applicantId=?1 order by e.id desc", access.user().id);
  }

  @PostMapping("/store-registrations")
  @ResponseStatus(org.springframework.http.HttpStatus.CREATED)
  public Store register(@Valid @RequestBody StoreInput input) {
    User owner = data.lock(User.class, access.user().id);
    Store store = copy(new Store(), input);
    store.applicantId = owner.id;
    store.reviewStatus = StoreReviewStatus.PENDING;
    store.reviewRevision = 1;
    store.active = true;
    store.registrationKey = identity(store);
    data.save(store);
    grant(store.id, owner);
    auditReview(store, "STORE_REGISTERED");
    return store;
  }

  @PutMapping("/store-registrations/{id}")
  public Store resubmit(@PathVariable Long id, @Valid @RequestBody StoreInput input) {
    Store store = data.lock(Store.class, id);
    if (!access.user().id.equals(store.applicantId)) throw new AccessDeniedException("Solicitante");
    if (store.reviewStatus != StoreReviewStatus.OBSERVED)
      throw new Conflict("Solo se puede reenviar una solicitud observada");
    copy(store, input);
    store.active = false;
    store.reviewStatus = StoreReviewStatus.PENDING;
    store.reviewReason = null;
    store.reviewRevision++;
    store.registrationKey = identity(store);
    auditReview(store, "STORE_RESUBMITTED");
    return store;
  }

  @PostMapping("/store-registrations/{id}/review")
  public Store review(@PathVariable Long id, @Valid @RequestBody ReviewInput input) {
    access.platformOnly();
    Store store = data.lock(Store.class, id);
    if (store.applicantId == null
        || store.reviewStatus != StoreReviewStatus.PENDING
        || store.reviewRevision != input.revision())
      throw new Conflict("La solicitud cambió. Actualice la lista antes de revisarla");
    if (input.status() == StoreReviewStatus.PENDING)
      throw new IllegalArgumentException("Seleccione una decisión de revisión");
    boolean approved = input.status() == StoreReviewStatus.APPROVED;
    if (!approved && (input.reason() == null || input.reason().isBlank()))
      throw new IllegalArgumentException("Indique el motivo de la decisión");
    store.reviewStatus = input.status();
    store.active = approved;
    store.reviewReason = approved ? null : input.reason().strip();
    auditReview(store, "STORE_" + input.status());
    return store;
  }

  @GetMapping("/store-registrations/{id}/history")
  public List<Audit> history(@PathVariable Long id) {
    Store store = data.get(Store.class, id);
    if (store.applicantId == null
        || (!access.platform() && !access.user().id.equals(store.applicantId)))
      throw new AccessDeniedException("Solicitante");
    return data.list(
        Audit.class, "where e.storeId=?1 and e.reviewRevision is not null order by e.id", id);
  }

  @PostMapping("/stores")
  public Store createStore(@Valid @RequestBody StoreInput r) {
    access.platformOnly();
    Store store = copy(new Store(), r);
    data.save(store);
    audit(store.id, "CREATE_STORE", store.id);
    return store;
  }

  @PutMapping("/stores/{id}")
  public Store editStore(@PathVariable Long id, @Valid @RequestBody StoreInput r) {
    Store store = access.store(id, true);
    if ((!access.platform() || store.reviewStatus == StoreReviewStatus.PENDING)
        && r.active() != store.active)
      throw new AccessDeniedException("No puede cambiar el estado operativo por esta vía");
    copy(store, r);
    if (store.applicantId != null) {
      store.registrationKey = identity(store);
      store.reviewRevision++;
      auditReview(store, "STORE_EDITED");
      return store;
    }
    audit(id, "EDIT_STORE", id);
    return store;
  }

  private Store copy(Store s, StoreInput r) {
    s.name = r.name().strip();
    s.businessType = r.businessType().strip();
    s.address = r.address() == null ? null : r.address().strip();
    s.phone = r.phone() == null ? null : r.phone().strip();
    s.active = r.active();
    return s;
  }

  @GetMapping("/users")
  public Object users() {
    access.platformOnly();
    return data.list(User.class, "").stream().map(pe.fiadoya.iam.api.AuthController::view).toList();
  }

  @PostMapping("/stores/{id}/admins/{userId}")
  public void assign(@PathVariable Long id, @PathVariable Long userId) {
    access.platformOnly();
    Store store = data.lock(Store.class, id);
    if (store.reviewSuspended())
      throw new Conflict("El establecimiento está suspendido por revisión");
    User u = data.lock(User.class, userId);
    if (u.role.equals("PLATFORM_ADMIN"))
      throw new IllegalArgumentException("Seleccione un usuario de comercio");
    grant(id, u);
  }

  private void grant(Long id, User u) {
    if (!"PLATFORM_ADMIN".equals(u.role)) u.role = "STORE_ADMIN";
    if (data.first(Membership.class, "where e.storeId=?1 and e.userId=?2", id, u.id).isEmpty()) {
      Membership m = new Membership();
      m.storeId = id;
      m.userId = u.id;
      data.save(m);
    }
  }

  private static String identity(Store store) {
    try {
      String value = normalize(store.name) + "\n" + normalize(store.address);
      return HexFormat.of()
          .formatHex(
              MessageDigest.getInstance("SHA-256").digest(value.getBytes(StandardCharsets.UTF_8)));
    } catch (NoSuchAlgorithmException e) {
      throw new IllegalStateException(e);
    }
  }

  private static String normalize(String value) {
    return value == null
        ? ""
        : Normalizer.normalize(value, Normalizer.Form.NFKC)
            .replaceAll("(?U)\\s+", " ")
            .strip()
            .toLowerCase(Locale.ROOT);
  }

  private void auditReview(Store store, String action) {
    Audit event = event(store.id, action, store.id);
    event.reviewRevision = store.reviewRevision;
    event.reviewReason = store.reviewReason;
    try {
      event.storeSnapshot = json.writeValueAsString(store);
    } catch (JsonProcessingException e) {
      throw new IllegalStateException("No se pudo guardar el historial del establecimiento", e);
    }
    data.save(event);
  }

  private void audit(Long storeId, String action, Long id) {
    data.save(event(storeId, action, id));
  }

  private Audit event(Long storeId, String action, Long id) {
    Audit x = new Audit();
    x.storeId = storeId;
    x.actorId = access.user().id;
    x.action = action;
    x.resource = id.toString();
    x.occurredAt = java.time.Instant.now();
    return x;
  }
}
