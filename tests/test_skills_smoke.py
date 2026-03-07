"""Smoke tests for skill scripts — verify they run and produce valid JSON.

Each test runs a single script with minimal arguments and checks:
1. Exit code is 0
2. Output is valid JSON
3. status == "success"

These tests use only packages in the base install (numpy, scipy, pandas,
scikit-image, networkx). Scripts needing Biopython/RDKit/scanpy are
tested separately in test_skills_bio.py.
"""
import pytest
from pathlib import Path
from tests.conftest import run_script, SKILLS_DIR


# ---------------------------------------------------------------------------
# Molecular biology (CPU-only, no Biopython needed)
# ---------------------------------------------------------------------------

class TestMolecularBiology:
    DOMAIN = SKILLS_DIR / "molecular-biology" / "scripts"

    def test_reverse_complement(self):
        r = run_script(str(self.DOMAIN / "reverse_complement.py"),
                       ["--sequence", "ATCGATCG"])
        assert r["status"] == "success"
        assert r["reverse_complement"] == "CGATCGAT"
        assert r["gc_content"] == 50.0

    @pytest.mark.skipif(True, reason="Requires biopython: uv pip install biopython")
    def test_nucleotide_composition(self, fasta_file):
        r = run_script(str(self.DOMAIN / "nucleotide_composition.py"),
                       ["--input", str(fasta_file)])
        assert r["status"] == "success"
        assert r["n_sequences"] >= 1

    @pytest.mark.skipif(True, reason="Requires biopython: uv pip install biopython")
    def test_motif_finder(self, fasta_file):
        r = run_script(str(self.DOMAIN / "motif_finder.py"),
                       ["--sequences", str(fasta_file)])
        assert r["status"] == "success"

    def test_primer_design_fallback(self):
        seq = "ATCG" * 65  # 260bp
        r = run_script(str(self.DOMAIN / "primer_design.py"),
                       ["--sequence", seq])
        assert r["status"] == "success"
        assert r["pairs_found"] > 0


# ---------------------------------------------------------------------------
# Physiology
# ---------------------------------------------------------------------------

class TestPhysiology:
    DOMAIN = SKILLS_DIR / "physiology-modeling" / "scripts"

    def test_hemodynamics(self):
        r = run_script(str(self.DOMAIN / "hemodynamics.py"),
                       ["--heart-rate", "72", "--systolic", "120",
                        "--diastolic", "80", "--height", "175", "--weight", "70"])
        assert r["status"] == "success"
        assert 80 < r["derived"]["map_mmhg"] < 110

    def test_respiratory_mechanics(self):
        r = run_script(str(self.DOMAIN / "respiratory_mechanics.py"),
                       ["--task", "spirometry", "--fvc", "4.5", "--fev1", "3.6"])
        assert r["status"] == "success"
        assert r["fev1_fvc_ratio"] == pytest.approx(0.8, abs=0.01)

    def test_pk_modeling(self, csv_file, tmp_dir):
        # Create PK-specific CSV
        pk = tmp_dir / "pk.csv"
        pk.write_text("time,conc,extra\n0.5,0.4,10\n1,0.3,8\n2,0.2,5\n4,0.1,2\n8,0.03,0.8\n12,0.01,0.3\n")
        r = run_script(str(self.DOMAIN / "pk_modeling.py"),
                       ["--input", str(pk), "--model", "nca", "--dose", "100"])
        assert r["status"] == "success"
        assert r["pk_parameters"]["half_life_h"] > 0


# ---------------------------------------------------------------------------
# Biochemistry
# ---------------------------------------------------------------------------

class TestBiochemistry:
    DOMAIN = SKILLS_DIR / "biochemistry-structural" / "scripts"

    def test_enzyme_kinetics(self, csv_file):
        r = run_script(str(self.DOMAIN / "enzyme_kinetics.py"),
                       ["--input", str(csv_file)])
        assert r["status"] == "success"
        assert r["r_squared"] > 0.9

    def test_thermal_shift(self, tmp_dir):
        tsv = tmp_dir / "thermal.csv"
        lines = ["temp,signal"]
        for t in range(20, 85, 5):
            import math
            sig = 1 / (1 + math.exp(-(t - 55) / 3))
            lines.append(f"{t},{sig:.3f}")
        tsv.write_text("\n".join(lines))
        r = run_script(str(self.DOMAIN / "thermal_shift.py"),
                       ["--input", str(tsv)])
        assert r["status"] == "success"


# ---------------------------------------------------------------------------
# Synthetic biology
# ---------------------------------------------------------------------------

class TestSyntheticBiology:
    DOMAIN = SKILLS_DIR / "synthetic-biology" / "scripts"

    def test_codon_optimization(self):
        r = run_script(str(self.DOMAIN / "codon_optimization.py"),
                       ["--sequence", "MKVLWAALLVTFLAGCQA", "--organism", "ecoli"])
        assert r["status"] == "success"
        assert r["optimized_dna_length"] > 0

    def test_pathway_design(self):
        r = run_script(str(self.DOMAIN / "pathway_design.py"),
                       ["--substrate", "glucose", "--product", "ethanol", "--host", "yeast"])
        assert r["status"] == "success"
        assert r["n_steps"] > 0

    def test_genome_engineering(self):
        r = run_script(str(self.DOMAIN / "genome_engineering.py"),
                       ["--target-gene", "BRCA1", "--organism", "human", "--strategy", "knockout"])
        assert r["status"] == "success"


# ---------------------------------------------------------------------------
# Systems biology
# ---------------------------------------------------------------------------

class TestSystemsBiology:
    DOMAIN = SKILLS_DIR / "systems-biology" / "scripts"

    def test_metabolic_simulation(self, fasta_file):
        r = run_script(str(self.DOMAIN / "metabolic_simulation.py"),
                       ["--model", str(fasta_file), "--duration", "10", "--steps", "100"])
        assert r["status"] == "success"

    def test_pathway_enrichment(self, tmp_dir):
        genes = tmp_dir / "genes.txt"
        genes.write_text("TP53\nBRCA1\nEGFR\nKRAS\nMYC\nPTEN\nAPC\nRB1\n")
        r = run_script(str(self.DOMAIN / "pathway_enrichment.py"),
                       ["--gene-list", str(genes)])
        assert r["status"] == "success"


# ---------------------------------------------------------------------------
# Biophysics
# ---------------------------------------------------------------------------

class TestBiophysics:
    DOMAIN = SKILLS_DIR / "biophysics-modeling" / "scripts"

    def test_disorder_prediction(self):
        r = run_script(str(self.DOMAIN / "disorder_prediction.py"),
                       ["--sequence", "MKVLWAALLVTFLAGCQAKVEQAVETEPEPELRQQTEWQSGQ"])
        assert r["status"] == "success"
        assert 0 <= r["pct_disordered"] <= 100


# ---------------------------------------------------------------------------
# Bioengineering
# ---------------------------------------------------------------------------

class TestBioengineering:
    DOMAIN = SKILLS_DIR / "bioengineering-design" / "scripts"

    def test_protein_design(self):
        r = run_script(str(self.DOMAIN / "protein_design.py"),
                       ["--sequence", "MKVLWAALLVTFLAGCQA", "--task", "stability"])
        assert r["status"] == "success"
        assert r["mutations_screened"] > 0


# ---------------------------------------------------------------------------
# Base module
# ---------------------------------------------------------------------------

class TestBaseModule:

    def test_gpu_available_returns_bool(self):
        from bioagent.skills.base import gpu_available
        assert isinstance(gpu_available(), bool)

    def test_reverse_complement(self):
        from bioagent.skills.base import reverse_complement
        assert reverse_complement("ATCG") == "CGAT"

    def test_calc_gc(self):
        from bioagent.skills.base import calc_gc
        assert calc_gc("ATCGATCG") == 50.0
        assert calc_gc("GGCC") == 100.0
        assert calc_gc("AATT") == 0.0

    def test_load_fasta_fallback(self, fasta_file):
        from bioagent.skills.base import load_fasta
        records = load_fasta(str(fasta_file))
        assert len(records) == 2
        assert records[0][0] == "seq1"

    def test_trapz(self):
        from bioagent.skills.base import trapz
        import numpy as np
        assert trapz(np.array([1, 2, 3]), np.array([0, 1, 2])) == pytest.approx(4.0)
