"""Reusable GitHub responses for the protected check and the independent merger."""

from ops.github_app_vps import primary


def branch_protection(required):
    return {
        "enforce_admins": {"enabled": True},
        "required_pull_request_reviews": {"required_approving_review_count": 0},
        "allow_force_pushes": {"enabled": False},
        "allow_deletions": {"enabled": False},
        "required_status_checks": {
            "strict": True,
            "contexts": list(required),
            "checks": [{"context": k, "app_id": v} for k, v in required.items()],
        },
    }


def ci_results():
    run = dict(
        id=45,
        event="pull_request",
        workflow_id=231843118,
        path=".github/workflows/ci.yml",
        head_sha="a" * 40,
        run_attempt=1,
        check_suite_id=33,
        status="completed",
        pull_requests=[{"number": 12, "head": {"sha": "a" * 40}, "base": {"sha": "b" * 40}}],
        repository={"id": 1152008756},
        head_repository={"id": 1152008756},
    )
    jobs = [
        dict(
            id=i,
            name=n,
            head_sha="a" * 40,
            status="completed",
            conclusion="success",
            run_id=45,
            run_attempt=1,
            check_run_url=f"https://api.github.com/repos/zoologov/beadloom/check-runs/{i}",
        )
        for i, n in enumerate(primary.ACTIONS, 1)
    ]
    checks = [dict(job, app={"id": 15368}, check_suite={"id": 33}) for job in jobs]
    return (
        run,
        dict(total_count=len(jobs), jobs=jobs),
        dict(total_count=len(checks), check_runs=checks),
    )
