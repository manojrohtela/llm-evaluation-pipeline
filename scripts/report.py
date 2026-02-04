"""
Generate evaluation report
"""
import sqlite3
from typing import List, Tuple


DB_PATH = "evaluation.db"


def generate_report():
    """Generate evaluation report"""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    # Get all runs with scores
    cursor.execute("""
        SELECT 
            r.id,
            r.model_name,
            p.prompt,
            s.relevance,
            s.correctness,
            s.completeness,
            s.hallucination_flag,
            s.notes
        FROM runs r
        JOIN prompts p ON r.prompt_id = p.id
        LEFT JOIN scores s ON r.id = s.run_id
        ORDER BY r.created_at DESC
    """)
    
    results = cursor.fetchall()
    
    if not results:
        print("No runs found in database")
        conn.close()
        return
    
    print("=" * 80)
    print("LLM Evaluation Report")
    print("=" * 80)
    print()
    
    # Summary statistics
    cursor.execute("""
        SELECT 
            COUNT(DISTINCT r.id) as total_runs,
            COUNT(DISTINCT r.model_name) as total_models,
            AVG(s.relevance) as avg_relevance,
            AVG(s.correctness) as avg_correctness,
            AVG(s.completeness) as avg_completeness,
            SUM(CASE WHEN s.hallucination_flag = 1 THEN 1 ELSE 0 END) as hallucination_count
        FROM runs r
        LEFT JOIN scores s ON r.id = s.run_id
    """)
    
    summary = cursor.fetchone()
    total_runs, total_models, avg_relevance, avg_correctness, avg_completeness, hallucination_count = summary
    
    print("Summary Statistics:")
    print(f"  Total Runs: {total_runs}")
    print(f"  Total Models: {total_models}")
    if avg_relevance:
        print(f"  Average Relevance: {avg_relevance:.2f}")
        print(f"  Average Correctness: {avg_correctness:.2f}")
        print(f"  Average Completeness: {avg_completeness:.2f}")
        print(f"  Hallucination Count: {hallucination_count}")
    print()
    
    # Detailed results
    print("Detailed Results:")
    print("-" * 80)
    
    for result in results:
        run_id, model_name, prompt, relevance, correctness, completeness, hallucination_flag, notes = result
        
        print(f"\nRun ID: {run_id}")
        print(f"Model: {model_name}")
        print(f"Prompt: {prompt[:80]}...")
        
        if relevance is not None:
            print(f"Scores:")
            print(f"  Relevance: {relevance}")
            print(f"  Correctness: {correctness}")
            print(f"  Completeness: {completeness}")
            print(f"  Hallucination: {'Yes' if hallucination_flag else 'No'}")
            if notes:
                print(f"  Notes: {notes}")
        else:
            print("  [Not yet evaluated]")
        
        print("-" * 80)
    
    conn.close()


if __name__ == "__main__":
    generate_report()
