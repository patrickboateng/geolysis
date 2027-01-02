import pytest

from geolysis.bearing_capacity.abc import create_abc_4_cohesionless_soils


class TestBowlesABC:
    @pytest.mark.parametrize(
        [
            "corrected_spt_n_value",
            "tol_settlement",
            "depth",
            "width",
            "footing_shape",
            "foundation_type",
            "expected",
        ],
        [
            (12.0, 20.0, 1.5, 1.2, "square", "pad", (240.78, 346.7)),
            (12.0, 20.0, 1.5, 1.3, "square", "pad", (229.45, 387.8)),
        ],
    )
    def test_bowles_abc_4_pad_foundation(
            self,
            corrected_spt_n_value,
            tol_settlement,
            depth,
            width,
            footing_shape,
            foundation_type,
            expected,
    ):
        bowles = create_abc_4_cohesionless_soils(
            corrected_spt_n_value=corrected_spt_n_value,
            tol_settlement=tol_settlement,
            depth=depth,
            width=width,
            shape=footing_shape,
            foundation_type=foundation_type,
            abc_method="bowles",
        )
        exp_abc, exp_load = expected
        assert bowles.allowable_bearing_capacity() == pytest.approx(exp_abc,
                                                                    rel=0.01)
        # assert bowles.allowable_applied_load() == pytest.approx(exp_load,
        #                                                         rel=0.01)

    @pytest.mark.parametrize(
        [
            "corrected_spt_n_value",
            "tol_settlement",
            "depth",
            "width",
            "footing_shape",
            "foundation_type",
            "expected",
        ],
        [(12.0, 20.0, 1.5, 1.2, "square", "mat", 150.55)],
    )
    def test_bowles_abc_4_mat_foundation(
            self,
            corrected_spt_n_value,
            tol_settlement,
            depth,
            width,
            footing_shape,
            foundation_type,
            expected,
    ):
        bowles = create_abc_4_cohesionless_soils(
            corrected_spt_n_value=corrected_spt_n_value,
            tol_settlement=tol_settlement,
            depth=depth,
            width=width,
            shape=footing_shape,
            foundation_type=foundation_type,
            abc_method="bowles",
        )
        assert bowles.allowable_bearing_capacity() == pytest.approx(
            expected=expected, rel=0.01
        )
