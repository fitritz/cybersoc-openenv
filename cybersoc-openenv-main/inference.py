import os
import re
from openai import OpenAI

from env.environment import CyberSOCEnv
from env.tasks import ACTIONS


TASK_ORDER = ["easy", "medium", "hard"]
EPISODES_PER_TASK = 2
MAX_STEPS = 8
DEFAULT_SEED = 11


def require_env(name):
    value = os.getenv(name)
    if not value:
        raise RuntimeError(f"Missing required environment variable: {name}")
    return value


def parse_action(raw_text):
    if raw_text is None:
        return 1

    text = raw_text.strip().lower()
    match = re.search(r"\b([0-4])\b", text)
    if match:
        return int(match.group(1))

    for action_id, action_name in ACTIONS.items():
        if action_name in text:
            return action_id

    return 1


def fallback_action(state):
    if state.exfil_bytes > 0:
        return 4
    if state.malware_detected:
        return 3
    if state.failed_logins > 20:
        return 2
    return 1


def main():
    api_base_url = require_env("API_BASE_URL")
    model_name = require_env("MODEL_NAME")
    # Competition requirement explicitly asks for HF_TOKEN.
    api_key = os.getenv("HF_TOKEN") or os.getenv("OPENAI_API_KEY")
    if not api_key:
        raise RuntimeError("Missing API key. Set HF_TOKEN (preferred) or OPENAI_API_KEY.")

    seed = int(os.getenv("SEED", str(DEFAULT_SEED)))

    client = OpenAI(base_url=api_base_url, api_key=api_key)
    env = CyberSOCEnv(seed=seed)

    per_task_scores = {name: [] for name in TASK_ORDER}

    for task_name in TASK_ORDER:
        for episode in range(EPISODES_PER_TASK):
            episode_seed = seed + episode
            state = env.reset(task_name=task_name, seed=episode_seed)
            done = False
            total_reward = 0.0
            step_count = 0

            while not done and step_count < MAX_STEPS:
                step_count += 1
                prompt = f"""
                You are a SOC analyst. Return only one integer from 0 to 4.

                Task: {state.task_name}
                Phase: {state.phase}
                Alert: {state.alert_type}
                failed_logins: {state.failed_logins}
                malware_detected: {state.malware_detected}
                network_traffic: {state.network_traffic}
                severity: {state.severity}
                source_ip_reputation: {state.source_ip_reputation}
                host_criticality: {state.host_criticality}
                user_risk_score: {state.user_risk_score}
                exfil_bytes: {state.exfil_bytes}
                containment_status: {state.containment_status}
                evidence_collected: {state.evidence_collected}

                Actions:
                0 ignore
                1 investigate_logs
                2 block_ip
                3 isolate_host
                4 escalate_incident
                """

                try:
                    response = client.chat.completions.create(
                        model=model_name,
                        messages=[{"role": "user", "content": prompt}],
                        temperature=0.0,
                    )
                    content = response.choices[0].message.content
                    action = parse_action(content)
                except Exception:
                    action = fallback_action(state)

                state, reward, done, _ = env.step(action)
                total_reward += reward.value

            per_task_scores[task_name].append(total_reward)

    flat_scores = [score for scores in per_task_scores.values() for score in scores]
    mean_score = sum(flat_scores) / max(1, len(flat_scores))

    print("Reproducible baseline results")
    print(f"seed={seed}, episodes_per_task={EPISODES_PER_TASK}")
    for task_name in TASK_ORDER:
        values = per_task_scores[task_name]
        task_avg = sum(values) / max(1, len(values))
        print(f"{task_name}: runs={values}, avg={task_avg:.3f}")
    print(f"overall_avg={mean_score:.3f}")


if __name__ == "__main__":
    main()