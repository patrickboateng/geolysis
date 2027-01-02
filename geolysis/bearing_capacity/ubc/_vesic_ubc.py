from geolysis.foundation import Shape
from geolysis.utils import (
    atan, cotdeg, exp, isclose, pi, round_, sindeg, tandeg)

from ._core import UltimateBearingCapacity

__all__ = ["VesicUltimateBearingCapacity"]


class VesicBearingCapacityFactors:

    @classmethod
    @round_(ndigits=2)
    def n_c(cls, friction_angle: float) -> float:
        if isclose(friction_angle, 0.0):
            _n_c = 5.14
        else:
            _n_c = cotdeg(friction_angle) * (cls.n_q(friction_angle) - 1.0)
        return _n_c

    @classmethod
    @round_(ndigits=2)
    def n_q(cls, friction_angle: float) -> float:
        return tandeg(45.0 + friction_angle / 2.0) ** 2.0 * exp(
            pi * tandeg(friction_angle)
        )

    @classmethod
    @round_(ndigits=2)
    def n_gamma(cls, friction_angle: float) -> float:
        return 2.0 * (cls.n_q(friction_angle) + 1.0) * tandeg(friction_angle)


class VesicShapeFactors:
    @classmethod
    @round_(ndigits=3)
    def s_c(
        cls,
        friction_angle: float,
        f_width: float,
        f_length: float,
        f_shape: Shape,
    ) -> float:
        n_q = VesicBearingCapacityFactors.n_q(friction_angle)
        n_c = VesicBearingCapacityFactors.n_c(friction_angle)

        if f_shape == Shape.STRIP:
            _s_c = 1.0
        else:
            _s_c = 1.0 + (f_width / f_length) * (n_q / n_c)

        return _s_c

    @classmethod
    @round_(ndigits=3)
    def s_q(
        cls,
        friction_angle: float,
        f_width: float,
        f_length: float,
        f_shape: Shape,
    ) -> float:
        if f_shape == Shape.STRIP:
            _s_q = 1.0
        else:
            _s_q = 1.0 + (f_width / f_length) * tandeg(friction_angle)
        return _s_q

    @classmethod
    @round_(ndigits=3)
    def s_gamma(cls, f_width: float, f_length: float, f_shape: Shape) -> float:
        if f_shape == Shape.STRIP:
            _s_gamma = 1.0
        else:
            _s_gamma = 1.0 - 0.4 * (f_width / f_length)
        return _s_gamma


class VesicDepthFactors:

    @classmethod
    def _d_c(
        cls,
        friction_angle: float,
        f_depth: float,
        f_width: float,
    ) -> float:
        d_q = cls.d_q(friction_angle, f_depth, f_width)
        n_c = VesicBearingCapacityFactors.n_c(friction_angle)
        return d_q - ((1.0 - d_q) / (n_c * tandeg(friction_angle)))

    @classmethod
    @round_(ndigits=3)
    def d_c(
        cls,
        friction_angle: float,
        f_depth: float,
        f_width: float,
    ) -> float:
        d2w = round(f_depth / f_width, 1)

        if d2w <= 1.0:
            if isclose(friction_angle, 0.0):
                _d_c = 1.0 + 0.4 * d2w
            else:
                _d_c = cls._d_c(friction_angle, f_depth, f_width)
        else:
            if isclose(friction_angle, 0.0):
                _d_c = 1.0 + 0.4 * atan(d2w)
            else:
                _d_c = cls._d_c(friction_angle, f_depth, f_width)

        return _d_c

    @classmethod
    @round_(ndigits=3)
    def d_q(
        cls,
        friction_angle: float,
        f_depth: float,
        f_width: float,
    ) -> float:
        d2w = f_depth / f_width

        if d2w <= 1.0:
            if isclose(friction_angle, 0.0):
                _d_q = 1.0
            else:
                _d_q = (
                    1.0
                    + 2
                    * tandeg(friction_angle)
                    * (1 - sindeg(friction_angle)) ** 2
                    * d2w
                )
        else:
            if isclose(friction_angle, 0.0):
                _d_q = 1.0
            else:
                _d_q = 1.0 + (
                    2.0 * tandeg(friction_angle) *
                    (1 - sindeg(friction_angle)) ** 2
                ) * atan(d2w)
        return _d_q

    @classmethod
    def d_gamma(cls) -> float:
        return 1.0


class VesicInclinationFactors:

    @classmethod
    @round_(ndigits=3)
    def i_c(cls, load_angle: float) -> float:
        return (1.0 - load_angle / 90.0) ** 2.0

    @classmethod
    @round_(ndigits=3)
    def i_q(cls, load_angle: float) -> float:
        return cls.i_c(load_angle)

    @classmethod
    @round_(ndigits=3)
    def i_gamma(cls, friction_angle: float, load_angle: float) -> float:
        if isclose(friction_angle, 0.0):
            _i_gamma = 1.0
        else:
            _i_gamma = (1.0 - load_angle / friction_angle) ** 2.0
        return _i_gamma


class VesicUltimateBearingCapacity(UltimateBearingCapacity):
    """Ultimate bearing capacity for soils according to `Vesic (1973)`.

    See [implementation](../formulas/) # TODO: fix the link
    for more details on bearing capacity equation used.
    """

    @property
    def n_c(self) -> float:
        r"""Bearing capacity factor $N_c$."""
        return VesicBearingCapacityFactors.n_c(self.friction_angle)

    @property
    def n_q(self) -> float:
        r"""Bearing capacity factor $N_q$."""
        return VesicBearingCapacityFactors.n_q(self.friction_angle)

    @property
    def n_gamma(self) -> float:
        r"""Bearing capacity factor $N_{\gamma}$."""
        return VesicBearingCapacityFactors.n_gamma(self.friction_angle)

    @property
    def s_c(self) -> float:
        r"""Shape factor $S_c$."""
        width, length, shape = self.foundation_size.footing_params()
        return VesicShapeFactors.s_c(self.friction_angle, width, length, shape)

    @property
    def s_q(self) -> float:
        r"""Shape factor $S_q$."""
        width, length, shape = self.foundation_size.footing_params()
        return VesicShapeFactors.s_q(self.friction_angle, width, length, shape)

    @property
    def s_gamma(self) -> float:
        r"""Shape factor $S_{\gamma}$."""
        width, length, shape = self.foundation_size.footing_params()
        return VesicShapeFactors.s_gamma(width, length, shape)

    @property
    def d_c(self) -> float:
        r"""Depth factor $D_c$."""
        depth, width = self.foundation_size.depth, self.foundation_size.width
        return VesicDepthFactors.d_c(self.friction_angle, depth, width)

    @property
    def d_q(self) -> float:
        r"""Depth factor $D_q$."""
        depth, width = self.foundation_size.depth, self.foundation_size.width
        return VesicDepthFactors.d_q(self.friction_angle, depth, width)

    @property
    def d_gamma(self) -> float:
        r"""Depth factor $D_{\gamma}$."""
        return VesicDepthFactors.d_gamma()

    @property
    def i_c(self) -> float:
        r"""Inclination factor $I_c$."""
        return VesicInclinationFactors.i_c(self.load_angle)

    @property
    def i_q(self) -> float:
        r"""Inclination factor $I_q$."""
        return VesicInclinationFactors.i_q(self.load_angle)

    @property
    def i_gamma(self) -> float:
        r"""Inclination factor $I_{\gamma}$."""
        return VesicInclinationFactors.i_gamma(self.friction_angle,
                                               self.load_angle)
