"""Deterministic unit tests for core reBorn_i analytical engines."""

import pytest

from app.services.blueprint_generator import _generate_fallback_plan
from app.services.career_simulation import run_career_simulation
from app.services.hiring_pipeline import simulate_hiring_pipeline
from app.services.market_radar import analyze_market
from app.services.rejection_engine import compute_rejection_risk, detect_domain
from app.utils.exceptions import HiringPipelineError, SimulationError


TECH_RESUME = """
SUMMARY
Senior Backend Engineer with 6 years of experience building scalable REST APIs and microservices.

EXPERIENCE
Senior Software Engineer | Acme Cloud | Jan 2021 - Present
- Built FastAPI and Python microservices processing 50k requests/minute, reducing latency by 35%.
- Deployed containerized workloads on AWS ECS with Docker, Kubernetes, and PostgreSQL.

SKILLS
Python, FastAPI, PostgreSQL, Docker, Kubernetes, AWS, Git, CI/CD, Microservices, REST
"""

TECH_JD = """
We are hiring a Senior Backend Engineer to build distributed microservices using Python, FastAPI,
PostgreSQL, Docker, Kubernetes, AWS, and Terraform. Must have strong system design skills,
CI/CD experience, and 5+ years of production backend engineering experience.
"""


class TestRejectionEngine:
    def test_domain_detection_tech_and_nontech(self):
        tech = detect_domain(
            resume_text=TECH_RESUME,
            jd_text=TECH_JD,
            resume_skills=["python", "fastapi", "docker", "kubernetes"],
            job_title="Senior Backend Engineer",
        )
        assert tech["domain"] == "Tech"
        assert tech["model_used"] == "TECH_MODEL"

        nontech = detect_domain(
            resume_text="Led brand management, digital marketing campaigns, SEO, and HubSpot CRM growth.",
            jd_text="Seeking a Marketing Manager skilled in SEO, SEM, HubSpot, Google Analytics, and brand strategy.",
            resume_skills=["marketing", "seo", "hubspot", "google analytics"],
            job_title="Marketing Manager",
        )
        assert nontech["domain"] == "Non-Tech"
        assert nontech["model_used"] == "NON_TECH_MODEL"

    def test_compute_rejection_risk_is_deterministic(self):
        r1 = compute_rejection_risk(
            resume_text=TECH_RESUME,
            resume_skills=["python", "fastapi", "postgresql", "docker"],
            resume_experience_level="senior",
            jd_text=TECH_JD,
            job_title="Senior Backend Engineer",
        )
        r2 = compute_rejection_risk(
            resume_text=TECH_RESUME,
            resume_skills=["python", "fastapi", "postgresql", "docker"],
            resume_experience_level="senior",
            jd_text=TECH_JD,
            job_title="Senior Backend Engineer",
        )
        assert r1["final_risk_percent"] == r2["final_risk_percent"]
        assert r1["risk_breakdown"] == r2["risk_breakdown"]
        assert 0.0 <= r1["final_risk_percent"] <= 100.0
        assert len(r1["component_scores"]) == 5
        assert r1["chart_base64"] is None


class TestHiringPipeline:
    def test_sequential_compounding_and_bottleneck(self):
        res = simulate_hiring_pipeline(
            {
                "ATS_risk": 0.2,
                "Recruiter_risk": 0.5,
                "Market_risk": 0.25,
                "Grammar_risk": 0.1,
                "Formatting_risk": 0.1,
                "domain": "TECH",
            }
        )
        surv = res["pipeline_survival"]
        assert surv["ATS_survival_raw"] == pytest.approx(0.8)
        assert surv["Recruiter_survival_raw"] == pytest.approx(0.5)
        assert surv["Market_survival_raw"] == pytest.approx(0.75)
        assert surv["ATS_stage_compounded"] == pytest.approx(0.8)
        assert surv["Recruiter_stage_compounded"] == pytest.approx(0.4)
        assert surv["Market_stage_compounded"] == pytest.approx(0.3)
        assert surv["Final_Interview_Probability"] == pytest.approx(0.3)
        assert res["primary_bottleneck_stage"] == "Recruiter"

    def test_clamping_and_validation_errors(self):
        res = simulate_hiring_pipeline(
            {
                "ATS_risk": -0.5,
                "Recruiter_risk": 1.8,
                "Market_risk": 0.2,
                "Grammar_risk": 0.0,
                "Formatting_risk": 0.0,
                "domain": "NON_TECH",
            }
        )
        assert res["pipeline_survival"]["ATS_survival_raw"] == 1.0
        assert res["pipeline_survival"]["Recruiter_survival_raw"] == 0.0

        with pytest.raises(HiringPipelineError):
            simulate_hiring_pipeline({"ATS_risk": 0.2})


class TestCareerSimulation:
    async def test_simulation_never_mutates_original_skills(self):
        original = ["python", "git"]
        snapshot = list(original)

        result = await run_career_simulation(
            resume_text=TECH_RESUME,
            resume_skills=original,
            resume_experience_level="mid",
            jd_text=TECH_JD,
            skills_to_add=["fastapi", "docker", "kubernetes", "aws", "terraform"],
            skills_to_remove=[],
        )

        assert original == snapshot
        assert result["original_skills"] == snapshot
        assert len(result["modified_skills"]) > len(original)
        assert result["after_metrics"].risk_score <= result["before_metrics"].risk_score
        assert result["risk_delta"] <= 0.0

    async def test_simulation_requires_changes(self):
        with pytest.raises(SimulationError):
            await run_career_simulation(
                resume_text=TECH_RESUME,
                resume_skills=["python"],
                resume_experience_level="mid",
                jd_text=TECH_JD,
                skills_to_add=[],
                skills_to_remove=[],
            )


class TestMarketAndBlueprint:
    async def test_market_radar_analyzes_dataset(self):
        radar = await analyze_market(
            user_skills=["python", "docker", "aws"],
            force_refresh=True,
        )
        assert radar.total_jobs_analyzed >= 15
        assert len(radar.top_skills) > 0
        assert radar.user_future_proof_score is not None
        assert 0.0 <= radar.user_future_proof_score <= 1.0
        assert "python" in radar.user_aligned_skills

    def test_blueprint_fallback_plans(self):
        plan_30 = _generate_fallback_plan(
            current_skills=["python"],
            skill_gaps=["docker", "kubernetes"],
            target_role="Backend Engineer",
            plan_type="30_day",
            risk_score=0.45,
        )
        plan_90 = _generate_fallback_plan(
            current_skills=["python"],
            skill_gaps=["docker", "kubernetes"],
            target_role="Backend Engineer",
            plan_type="90_day",
            risk_score=0.45,
        )
        assert plan_30["_fallback"] is True
        assert len(plan_30["weeks"]) == 4
        assert plan_90["_fallback"] is True
        assert len(plan_90["months"]) == 3
