# src/run.py

import yaml
from src.orchestrator.planner import PlannerAgent
from src.agents.data_agent import DataAgent
from src.agents.insight_agent import InsightAgent
from src.agents.evaluator_agent import EvaluatorAgent
from src.agents.creative_agent import CreativeAgent
from src.utils.logger import log_event


def load_config():
    with open("config.yaml", "r") as f:
        return yaml.safe_load(f)


def main():
    log_event("🚀 Starting Kasparro Agentic Marketing Analyst System")

    config = load_config()

    # Initialize agents
    data_agent = DataAgent()
    insight_agent = InsightAgent()
    evaluator_agent = EvaluatorAgent()
    creative_agent = CreativeAgent()
    planner = PlannerAgent()

    # STEP 1: Read sample data
    log_event("Step 1: Loading data...")
    data = data_agent.load_data("data/sample_facebook_ads.csv")

    # STEP 2: Diagnose data → produce insight report
    log_event("Step 2: Generating insight report...")
    insight_report = insight_agent.generate_insights(data["timeseries"], data["creative"])

    # STEP 3: Evaluate performance
    log_event("Step 3: Evaluating ROAS performance...")
    evaluation = evaluator_agent.evaluate_performance(insight_report)

    # STEP 4: Generate new creative ideas
    log_event("Step 4: Creating new creative recommendations...")
    creative_output = creative_agent.generate_creatives(insight_report["insight_text"])

    # STEP 5: Planner combines everything
    log_event("Step 5: Planner compiling final output...")
    final_output = planner.compile_output(
        insights=insight_report,
        evaluation=evaluation,
        creative=creative_output
    )

    # Save output
    with open("outputs/result.json", "w") as f:
        import json
        json.dump(final_output, f, indent=4)

    log_event("🎉 Analysis completed! Output saved to outputs/result.json")


if __name__ == "__main__":
    main()

