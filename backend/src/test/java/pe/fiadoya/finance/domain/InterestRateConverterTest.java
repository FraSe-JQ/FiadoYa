package pe.fiadoya.finance.domain;

import static org.junit.jupiter.api.Assertions.*;
import static pe.fiadoya.finance.domain.FinanceEngine.*;

import java.math.BigDecimal;
import java.time.*;
import org.junit.jupiter.api.Test;

class InterestRateConverterTest {
  static Rate rate() {
    return new Rate(new BigDecimal("24"), RateType.NOMINAL, 360, 30);
  }

  static Terms terms() {
    return new Terms(
        "PEN",
        new BigDecimal("1000"),
        12,
        15,
        LocalTime.of(23, 59),
        25,
        rate(),
        new Rate(new BigDecimal("35"), RateType.EFFECTIVE, 360, 0));
  }

  @Test
  void annualNominal24WithMonthlyCapitalizationProducesMonthly2Percent() {
    assertEquals(
        0, new BigDecimal("0.02").compareTo(new InterestRateConverter().effectiveRate(rate(), 30)));
  }

  @Test
  void quarterlyNominal6WithMonthlyCapitalizationProducesMonthly2Percent() {
    assertEquals(
        0,
        new BigDecimal("0.02")
            .compareTo(
                new InterestRateConverter()
                    .effectiveRate(new Rate(new BigDecimal("6"), RateType.NOMINAL, 90, 30), 30)));
  }

  @Test
  void effectiveMonthly2ProducesAnnual26824179456Percent() {
    assertEquals(
        new BigDecimal("0.268241795"),
        new InterestRateConverter()
            .effectiveRate(new Rate(new BigDecimal("2"), RateType.EFFECTIVE, 30, 0), 360)
            .setScale(9, java.math.RoundingMode.HALF_UP));
  }

  @Test
  void annualNominal24WithSevenDayCapitalizationUsesFractionalExponents() {
    Rate rate = new Rate(new BigDecimal("24"), RateType.NOMINAL, 360, 7);
    BigDecimal actual = rate.effective(30);
    BigDecimal expected = new BigDecimal("0.02015387933651424935634791884053594");
    assertTrue(
        actual.subtract(expected).abs().compareTo(new BigDecimal("1e-32")) < 0,
        () -> "TEM obtenida: " + actual);
  }

  @Test
  void rateDayBoundsAreEnforcedAndEffectiveRatesNeedNoCapitalization() {
    for (int invalid : new int[] {0, 361}) {
      assertThrows(
          IllegalArgumentException.class,
          () -> new Rate(BigDecimal.ONE, RateType.EFFECTIVE, invalid, 0));
      assertThrows(
          IllegalArgumentException.class,
          () -> new Rate(BigDecimal.ONE, RateType.NOMINAL, 360, invalid));
    }
    assertThrows(
        IllegalArgumentException.class, () -> new Rate(BigDecimal.ONE, RateType.NOMINAL, 90, 91));
    assertDoesNotThrow(() -> new Rate(BigDecimal.ONE, RateType.NOMINAL, 1, 1));
    assertDoesNotThrow(() -> new Rate(BigDecimal.ONE, RateType.NOMINAL, 360, 360));
    assertEquals(
        0,
        new BigDecimal("0.01")
            .compareTo(new Rate(BigDecimal.ONE, RateType.EFFECTIVE, 7, 0).effective(7)));
  }
}
