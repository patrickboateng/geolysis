from abc import ABC, abstractmethod
from typing import Annotated

from func_validator import MustBeNonNegative, MustBePositive, validate_params

from geolysis.foundation import Foundation
from geolysis.utils import arctandeg, isinf, round_, tandeg


class UBCMixin:
    """A mixin class for ultimate bearing capacity which implements the
    `ultimate_bearing_method` method.
    """

    def _cohesion_term(self, coef: float = 1.0) -> float:
        return coef * self.cohesion * self.n_c * self.s_c * self.d_c * self.i_c

    def _surcharge_term(self) -> float:
        depth = self.foundation_size.depth
        water_level = self.foundation_size.ground_water_level
        unit_wgt = self.moist_unit_wgt
        eop = unit_wgt * depth

        # If there is the presence of water table.
        if not isinf(water_level):
            if water_level < depth:
                d_1 = water_level
                # d2 is the distance from the footing base to water level
                d_2 = depth - d_1
                unit_wgt = self.saturated_unit_wgt - 9.81
                eop = self.moist_unit_wgt * d_1 + unit_wgt * d_2

        return eop * self.n_q * self.s_q * self.d_q * self.i_q

    def _embedment_term(self, coef: float = 0.5) -> float:
        depth = self.foundation_size.depth
        width = self.foundation_size.effective_width
        water_level = self.foundation_size.ground_water_level

        unit_wgt = self.moist_unit_wgt
        unit_wgt_water = 9.81  # Unit Weight of Water = "9.81 kN/m^3"

        if not isinf(water_level):
            unit_wgt = self.saturated_unit_wgt - unit_wgt_water

            if water_level >= depth:
                # d is the distance from the footing base to water level
                d = water_level - depth
                if d <= width:  # pragma: no branch
                    unit_wgt = (unit_wgt + (d / width) *
                                (self.moist_unit_wgt - unit_wgt))

        return (
            coef
            * unit_wgt
            * width
            * self.n_gamma
            * self.s_gamma
            * self.d_gamma
            * self.i_gamma
        )

    def _bearing_capacity(self) -> float:
        return (
            self._cohesion_term(1.0)
            + self._surcharge_term()
            + self._embedment_term(0.5)
        )

    @round_(ndigits=1)
    def ultimate_bearing_capacity(self) -> float:
        """Calculates the ultimate bearing capacity."""
        return self._bearing_capacity()


class UltimateBearingCapacity(UBCMixin, ABC):
    def __init__(
        self,
        friction_angle: float,
        cohesion: float,
        moist_unit_wgt: float,
        foundation_size: Foundation,
        saturated_unit_wgt: float = 20.5,
        apply_local_shear: bool = False,
    ) -> None:
        r"""
        :param friction_angle: Internal angle of friction for general
                               shear failure (degrees).
        :param cohesion: Cohesion of soil ($kPa$).
        :param moist_unit_wgt: Moist unit weight of soil ($kN/m^3$).
        :param foundation_size: Size of the foundation.
        :param saturated_unit_wgt: Saturated unit weight of soil ($kN/m^3$).
        :param factor_of_safety: Factor of safety against bearing
                                 capacity failure. Added in v0.12.0.
        :param apply_local_shear: Indicate whether bearing capacity
                                  failure is general shear or local
                                  shear failure.
        """
        self.friction_angle = friction_angle
        self.cohesion = cohesion
        self.moist_unit_wgt = moist_unit_wgt
        self.foundation_size = foundation_size
        self.saturated_unit_wgt = saturated_unit_wgt
        self.apply_local_shear = apply_local_shear

    @property
    def friction_angle(self) -> float:
        r"""Return friction angle for local shear in the case of local shear
        failure or general shear in the case of general shear failure.

        In the case of local shear failure:

        $$
        \phi' = \tan^{-1} \left(\frac{2}{3} \tan \phi\right)
        $$

        """
        friction_angle = self._friction_angle

        if self.apply_local_shear:
            friction_angle = arctandeg(
                (2.0 / 3.0) * tandeg(friction_angle))

        return friction_angle

    @friction_angle.setter
    @validate_params
    def friction_angle(
        self,
        friction_angle: Annotated[float, MustBeNonNegative()],
    ):
        self._friction_angle = friction_angle

    @property
    def cohesion(self) -> float:
        r"""Return cohesion for local shear in the case of local shear
        failure or general shear in the case of general shear failure.

        In the case of local shear failure:

        $$C^{'} = \dfrac{2}{3} \cdot C$$
        """
        if self.apply_local_shear:
            _coh = (2.0 / 3.0) * self._cohesion
        else:
            _coh = self._cohesion
        return _coh

    @cohesion.setter
    @validate_params
    def cohesion(self, cohesion: Annotated[float, MustBeNonNegative()]):
        self._cohesion = cohesion

    @property
    def moist_unit_wgt(self) -> float:
        """Moist unit weight of soil ($kN/m^3$)."""
        return self._moist_unit_wgt

    @moist_unit_wgt.setter
    @validate_params
    def moist_unit_wgt(
            self,
            moist_unit_wgt: Annotated[float, MustBePositive()]
    ):
        self._moist_unit_wgt = moist_unit_wgt

    @property
    def saturated_unit_wgt(self) -> float:
        """Saturated unit weight of soil ($kN/m^3$)."""
        return self._saturated_unit_wgt

    @saturated_unit_wgt.setter
    @validate_params
    def saturated_unit_wgt(
        self,
        saturated_unit_wgt: Annotated[float, MustBePositive()],
    ):
        self._saturated_unit_wgt = saturated_unit_wgt

    @property
    def load_angle(self):
        """Inclination of the applied load with the  vertical."""
        return self.foundation_size.load_angle

    @property
    def s_c(self) -> float:
        return 1.0

    @property
    def s_q(self) -> float:
        return 1.0

    @property
    def s_gamma(self) -> float:
        return 1.0

    @property
    def d_c(self) -> float:
        return 1.0

    @property
    def d_q(self) -> float:
        return 1.0

    @property
    def d_gamma(self) -> float:
        return 1.0

    @property
    def i_c(self) -> float:
        return 1.0

    @property
    def i_q(self) -> float:
        return 1.0

    @property
    def i_gamma(self) -> float:
        return 1.0

    @property
    @abstractmethod
    def n_c(self) -> float: ...

    @property
    @abstractmethod
    def n_q(self) -> float: ...

    @property
    @abstractmethod
    def n_gamma(self) -> float: ...
