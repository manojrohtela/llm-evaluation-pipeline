"""
Evaluate a run using rubric-based scoring
"""
import sqlite3
import argparse
from datetime import datetime
from typing import Dict, Tuple


DB_PATH = "evaluation.db"


class Evaluator:
    """Rubric-based evaluator for LLM responses"""
    
    def __init__(self):
        # Keywords for heuristic evaluation
        self.relevance_keywords = ["relevant", "related", "pertains", "addresses"]
        self.correctness_keywords = ["accurate", "correct", "factual", "true"]
        self.completeness_keywords = ["complete", "comprehensive", "thorough", "full"]
        self.hallucination_keywords = ["unknown", "uncertain", "cannot verify", "not found"]
    
    def evaluate(self, prompt: str, response: str) -> Dict[str, float]:
        """
        Evaluate response based on rubric
        
        Returns:
            Dictionary with scores and hallucination flag
        """
        # Relevance: Check if response addresses the prompt
        relevance = self._score_relevance(prompt, response)
        
        # Correctness: Heuristic check for factual accuracy indicators
        correctness = self._score_correctness(response)
        
        # Completeness: Check if response seems complete
        completeness = self._score_completeness(prompt, response)
        
        # Hallucination: Check for indicators of fabricated information
        hallucination = self._check_hallucination(response)
        
        return {
            "relevance": relevance,
            "correctness": correctness,
            "completeness": completeness,
            "hallucination_flag": hallucination
        }
    
    def _score_relevance(self, prompt: str, response: str) -> float:
        """Score relevance (0.0 - 1.0)"""
        prompt_lower = prompt.lower()
        response_lower = response.lower()
        
        # Check for keyword overlap
        prompt_words = set(prompt_lower.split())
        response_words = set(response_lower.split())
        
        if not prompt_words:
            return 0.5
        
        overlap = len(prompt_words & response_words) / len(prompt_words)
        
        # Boost score if response contains question words from prompt
        question_words = {"what", "how", "why", "when", "where", "who", "which"}
        has_question_words = any(qw in response_lower for qw in question_words if qw in prompt_lower)
        
        base_score = min(overlap * 1.5, 1.0)
        if has_question_words:
            base_score = min(base_score + 0.1, 1.0)
        
        return round(base_score, 2)
    
    def _score_correctness(self, response: str) -> float:
        """Score correctness (0.0 - 1.0)"""
        response_lower = response.lower()
        
        # Heuristic: Check for uncertainty indicators
        uncertainty_indicators = ["maybe", "perhaps", "might", "could", "possibly", "uncertain"]
        uncertainty_count = sum(1 for word in uncertainty_indicators if word in response_lower)
        
        # Heuristic: Check for factual language
        factual_indicators = ["is", "are", "was", "were", "fact", "definition"]
        factual_count = sum(1 for word in factual_indicators if word in response_lower)
        
        # Base score
        base_score = 0.7
        
        # Adjust based on indicators
        if uncertainty_count > 2:
            base_score -= 0.2
        if factual_count > 3:
            base_score += 0.2
        
        return round(max(0.0, min(1.0, base_score)), 2)
    
    def _score_completeness(self, prompt: str, response: str) -> float:
        """Score completeness (0.0 - 1.0)"""
        # Heuristic: Longer responses tend to be more complete
        response_length = len(response.split())
        
        # Check for completeness indicators
        completeness_indicators = ["complete", "comprehensive", "all", "every", "both"]
        response_lower = response.lower()
        has_indicators = any(indicator in response_lower for indicator in completeness_indicators)
        
        # Base score on length
        if response_length < 10:
            base_score = 0.3
        elif response_length < 30:
            base_score = 0.6
        elif response_length < 100:
            base_score = 0.8
        else:
            base_score = 0.9
        
        if has_indicators:
            base_score = min(base_score + 0.1, 1.0)
        
        return round(base_score, 2)
    
    def _check_hallucination(self, response: str) -> bool:
        """Check for hallucination indicators"""
        response_lower = response.lower()
        
        # Check for uncertainty or fabricated information indicators
        hallucination_indicators = [
            "i don't know",
            "cannot verify",
            "not found",
            "unknown",
            "uncertain",
            "possibly incorrect"
        ]
        
        return any(indicator in response_lower for indicator in hallucination_indicators)


def evaluate_run(run_id: int, notes: str = None):
    """Evaluate a specific run"""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    # Get run details
    cursor.execute("""
        SELECT r.id, r.model_name, r.response_text, p.prompt
        FROM runs r
        JOIN prompts p ON r.prompt_id = p.id
        WHERE r.id = ?
    """, (run_id,))
    
    result = cursor.fetchone()
    if not result:
        print(f"Run ID {run_id} not found")
        conn.close()
        return
    
    run_id_db, model_name, response_text, prompt = result
    
    # Evaluate
    evaluator = Evaluator()
    scores = evaluator.evaluate(prompt, response_text)
    
    # Save scores
    cursor.execute("""
        INSERT INTO scores (
            run_id, relevance, completeness, correctness,
            hallucination_flag, notes, created_at
        )
        VALUES (?, ?, ?, ?, ?, ?, ?)
    """, (
        run_id_db,
        scores["relevance"],
        scores["completeness"],
        scores["correctness"],
        scores["hallucination_flag"],
        notes or "",
        datetime.now()
    ))
    
    conn.commit()
    conn.close()
    
    # Print results
    print(f"\nRun ID: {run_id_db}")
    print(f"Model: {model_name}")
    print(f"Prompt: {prompt[:100]}...")
    print(f"\nScores:")
    print(f"- Relevance: {scores['relevance']}")
    print(f"- Correctness: {scores['correctness']}")
    print(f"- Completeness: {scores['completeness']}")
    print(f"- Hallucination: {scores['hallucination_flag']}")
    if notes:
        print(f"\nNotes: {notes}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Evaluate an LLM run")
    parser.add_argument("--run-id", type=int, required=True, help="Run ID to evaluate")
    parser.add_argument("--notes", help="Additional evaluation notes")
    
    args = parser.parse_args()
    
    evaluate_run(args.run_id, args.notes)
