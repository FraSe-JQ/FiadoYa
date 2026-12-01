package pe.fiadoya.finance.domain;

import static pe.fiadoya.finance.domain.FinanceEngine.*;

import ch.obermuhlner.math.big.BigDecimalMath;
import java.math.BigDecimal;
import java.math.MathContext;

public final class InterestRateConverter {
  private static final MathContext WORKING_PRECISION =
      new MathContext(MC.getPrecision() + 16, MC.getRoundingMode());

  /**
   * Convierte una tasa porcentual a una tasa efectiva decimal para d días comerciales. Efectiva:
   * i(d)=(1+i)^(d/D)-1. Nominal: i(d)=(1+j*c/D)^(d/c)-1. D es la periodicidad y c la
   * capitalización. Se conserva la precisión decimal de cálculo sin aplicar redondeo monetario.
   */
  public BigDecimal effectiveRate(Rate rate, int targetDays) {
    if (targetDays < 0) throw new IllegalArgumentException("Días negativos");
    BigDecimal decimalRate = rate.percent().movePointLeft(2);
    int sourceDays =
        rate.type() == RateType.EFFECTIVE ? rate.periodDays() : rate.capitalizationDays();
    BigDecimal periodicRate =
        rate.type() == RateType.EFFECTIVE
            ? decimalRate
            : decimalRate
                .multiply(BigDecimal.valueOf(rate.capitalizationDays()))
                .divide(BigDecimal.valueOf(rate.periodDays()), WORKING_PRECISION);
    BigDecimal exponent =
        BigDecimal.valueOf(targetDays).divide(BigDecimal.valueOf(sourceDays), WORKING_PRECISION);
    return BigDecimalMath.pow(BigDecimal.ONE.add(periodicRate), exponent, WORKING_PRECISION)
        .subtract(BigDecimal.ONE)
        .round(MC);
  }
}
