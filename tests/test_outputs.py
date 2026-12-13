"""Checks on the shipped outputs: the memo's numbers trace back to the tables, the tables
are internally consistent, and no unit-level survey data is in the repository."""
import shutil, subprocess, sys
import numpy as np
import pandas as pd
from conftest import ROOT

OUT = ROOT / "outputs"


def test_memo_rebuilds_and_every_number_traces(tmp_path):
    """Rebuild the memo from outputs/ in a scratch copy: every number must match a fact,
    and the rebuilt number trace must equal the shipped one."""
    shutil.copytree(ROOT / "src", tmp_path / "src")
    shutil.copytree(OUT, tmp_path / "outputs")
    run = subprocess.run([sys.executable, "src/18_step6_memo.py"], cwd=tmp_path,
                         capture_output=True, text=True, check=True)
    assert "not matched to a fact or label: none" in run.stdout
    new = pd.read_csv(tmp_path / "outputs" / "final" / "memo_number_trace.csv")
    old = pd.read_csv(OUT / "final" / "memo_number_trace.csv")
    assert list(new.fact) == list(old.fact) and len(old) > 100
    num = pd.to_numeric(old.value, errors="coerce").notna()
    assert np.allclose(new.value[num].astype(float), old.value[num].astype(float), rtol=1e-9)
    assert (new.value[~num] == old.value[~num]).all()


def test_price_table_is_consistent():
    p = pd.read_csv(OUT / "step5_emi_price_table_central.csv").sort_values("emi_rs")
    assert (p.SAM_crore_hh <= p.SAM_online_crore_hh).all()
    assert (p.SAM_online_crore_hh <= p.TAM_crore_hh).all()
    assert (np.diff(p.TAM_crore_hh) < 0).all() and (np.diff(p.SAM_crore_hh) < 0).all()
    assert ((p.TAM_lo95 <= p.TAM_crore_hh) & (p.TAM_crore_hh <= p.TAM_hi95)).all()
    pool = p.SAM_crore_hh * p.emi_rs * 12  # crore households x rupees = rupees crore
    assert np.allclose(pool, p.SAM_annual_emi_capacity_rs_crore, rtol=1e-3)


def test_headline_numbers_in_readme():
    p = pd.read_csv(OUT / "step5_emi_price_table_central.csv").set_index("emi_rs")
    readme = (ROOT / "README.md").read_text()
    assert f"{p.loc[1000, 'TAM_crore_hh']:.1f} crore households" in readme
    assert f"{p.loc[1000, 'SAM_crore_hh']:.1f} crore" in readme
    assert f"{p.loc[2000, 'TAM_crore_hh']:.1f} crore" in readme


def test_no_unit_level_data_in_repository():
    assert not (ROOT / "raw").exists() and not (ROOT / "data").exists()
    for f in ROOT.rglob("*.csv"):
        with open(f, newline="") as fh:
            header = fh.readline().lower()
            n = sum(1 for _ in fh)
        assert n < 5000, f"{f} has {n} rows: looks like household-level data"
        assert "hhid" not in header and "fsu" not in header.split(","), f
