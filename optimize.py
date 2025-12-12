import csv
from dataclasses import dataclass
import pulp as pl


@dataclass
class Job:
    task_id: int
    duration: int
    deadline: int
    reward: int


def read_jobs_from_csv(path: str) -> list[Job]:
    jobs = []
    with open(path, newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            jobs.append(
                Job(
                    task_id=int(row["task_id"]),
                    duration=int(row["time"]),
                    deadline=int(row["deadline"]),
                    reward=int(row["reward"]),
                )
            )
    return jobs


def write_output_csv(path: str, order: list[int]):
    with open(path, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(order)


def solve_jobs(jobs):
    # Горизонт планирования: максимум дедлайна
    T = max(job.deadline for job in jobs)

    # Создаем MILP-модель
    prob = pl.LpProblem("SingleMachineScheduling", pl.LpMaximize)

    # Создание бинарных переменных x[i,t]
    x = {}
    for job in jobs:
        latest_start = (
            job.deadline - job.duration
        )  # последняя точка старта, чтобы не нарушить дедлайн
        for t in range(0, latest_start + 1):
            x[(job.task_id, t)] = pl.LpVariable(f"x_{job.task_id}_{t}", cat="Binary")

    #  Ограничение 1: каждая задача может стартовать не более одного раза
    for job in jobs:
        prob += (
            pl.lpSum(x[(job.task_id, t)] for t in range(0, job.deadline - job.duration + 1))
            <= 1,
            f"job_{job.task_id}_start_once",
        )

    # Ограничение 2: в каждый момент времени выполняется не более одной задачи
    for tau in range(T):  # момент времени
        prob += (
            pl.lpSum(
                x[(job.task_id, t)]
                for job in jobs
                for t in range(0, job.deadline - job.duration + 1)
                if (job.task_id, t) in x and (t <= tau < t + job.duration)
            )
            <= 1,
            f"capacity_at_time_{tau}",
        )

    prob += pl.lpSum(
        job.reward * x[(job.task_id, t)]
        for job in jobs
        for t in range(0, job.deadline - job.duration + 1)
    )

    prob.solve(pl.PULP_CBC_CMD(msg=False))
    chosen = []
    for (i, t), var in x.items():
        if pl.value(var) > 0.5:
            chosen.append((t, i))

    chosen.sort()
    order = [i for (_, i) in chosen]

    total_reward = pl.value(prob.objective)

    return order, total_reward


if __name__ == "__main__":
    jobs = read_jobs_from_csv("input.csv")
    order, _ = solve_jobs(jobs)
    write_output_csv("output.csv", order)
