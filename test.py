from optimize import Job, solve_jobs


def test_sample():
    jobs = [
        Job(1, 1, 2, 1),
        Job(2, 5, 5, 2),
        Job(3, 1, 1, 2),
    ]

    order, total = solve_jobs(jobs)

    assert order == [3, 1]
    assert total == 3


def test_single_job():
    jobs = [
        Job(1, 2, 2, 10),
    ]

    order, total = solve_jobs(jobs)

    assert order == [1]
    assert total == 10


def test_all_infeasible():
    jobs = [
        Job(1, 5, 1, 100),
        Job(2, 3, 2, 50),
    ]

    order, total = solve_jobs(jobs)

    assert order == []
    assert total is None


def test_choose_combination():
    jobs = [
        Job(1, 3, 3, 10),
        Job(2, 1, 2, 6),
        Job(3, 1, 3, 6),
    ]

    order, total = solve_jobs(jobs)

    assert order == [3, 2]
    assert total == 12


def test_same_deadlines():
    jobs = [
        Job(1, 1, 3, 3),
        Job(2, 1, 3, 2),
        Job(3, 1, 3, 1),
    ]

    order, total = solve_jobs(jobs)

    assert order == [3, 2, 1]
    assert total == 6
