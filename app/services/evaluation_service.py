from app.agent.evaluation_agent import run_evaluation_agent

class EvaluationService:
    """Service to handle evaluation requests using the evaluation agent"""

    async def execute_evaluation(self, evaluation_type: str, **kwargs):
        """
        Execute evaluation using the evaluation agent.
        
        Args:
            evaluation_type: Type of evaluation ("grammar", "reading", or "listening")
            **kwargs: Additional parameters specific to evaluation type
        
        Returns:
            dict: Evaluation results
        """
        print(f"EVALUATION_SERVICE: Executing evaluation for type: {evaluation_type}")

        try:
            result = await run_evaluation_agent(evaluation_type, **kwargs)

            return {
                "message": "Evaluation completed successfully",
                "evaluation_type": evaluation_type,
                "status": "success",
                "data": {
                    "evaluation": result.get("evaluation", {})
                }
            }
        except Exception as e:
            print(f"EVALUATION_SERVICE: Error during {evaluation_type} evaluation: {e}")
            return {
                "error": str(e),
                "evaluation_type": evaluation_type
            }
