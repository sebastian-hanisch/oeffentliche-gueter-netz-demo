"""Presets: Vollständigkeit, gültige Werte, Standard-Preset = Standardeinstellungen; Permalink und Auswahlregler."""

import ogn_constants as C
import ogn_evaluation as ev
import ogn_presets as P


def test_every_preset_has_help_and_all_keys():
    assert set(C.PRESETS) == set(C.PRESET_HELP)
    for name, preset in C.PRESETS.items():
        assert set(preset) == set(P.PRESET_KEYS), name
        assert C.PRESET_HELP[name]


def test_preset_values_are_inside_the_slider_bounds():
    for preset in C.PRESETS.values():
        assert preset["kind"] in C.KINDS and preset["pick"] in C.PICKS
        assert C.N_MIN <= preset["n"] <= C.N_MAX and C.COST_MIN <= preset["cost"] <= C.COST_MAX
        assert C.Q_MIN <= preset["q"] <= C.Q_MAX and 0 <= preset["seed"] <= C.SEED_MAX


def test_default_preset_equals_the_default_settings():
    assert ev.Settings(**C.PRESETS["Standardfall (Voreinstellung)"]) == ev.Settings()


def test_setting_specs_cover_every_preset_key():
    assert set(P.PRESET_KEYS.values()) == set(P.SETTING_SPECS)


def test_clamp_value_limits_numbers_and_rejects_unknown_choices():
    assert P.clamp_value(P.SETTING_SPECS["cost_slider"], 5.0) == C.COST_MAX and P.clamp_value(P.SETTING_SPECS["q_slider"], -1.0) == C.Q_MIN
    assert P.clamp_value(P.SETTING_SPECS["n_slider"], 1000) == C.N_MAX and P.clamp_value(P.SETTING_SPECS["q_slider"], 0.3333) == 0.33
    assert P.clamp_value(P.SETTING_SPECS["pick_radio"], "hubs") == "hubs" and P.clamp_value(P.SETTING_SPECS["pick_radio"], "unsinn") is None
    assert P.clamp_value(P.SETTING_SPECS["kind_radio"], "kleinwelt") == "kleinwelt" and P.clamp_value(P.SETTING_SPECS["kind_radio"], "x") is None


def test_the_picks_and_kinds_have_labels():
    assert set(C.PICK_LABEL) == set(C.PICKS) and set(C.KIND_LABEL) == set(C.KINDS)


def test_the_substitute_sweep_straddles_the_threshold():
    assert min(C.Q_SWEEP) < 1.0 <= max(C.Q_SWEEP) and any(q > 1.0 for q in C.Q_SWEEP) and C.SUBST_SWEEP_N <= C.SUBST_MAX_N
