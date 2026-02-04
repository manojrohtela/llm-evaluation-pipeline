"""
Add a new prompt and run to the database
"""
import sqlite3
import argparse
from datetime import datetime


DB_PATH = "evaluation.db"


def add_run(prompt: str, model_name: str, response_text: str):
    """Add a prompt and run to the database"""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    # Add prompt
    cursor.execute("""
        INSERT INTO prompts (prompt, created_at)
        VALUES (?, ?)
    """, (prompt, datetime.now()))
    
    prompt_id = cursor.lastrowid
    
    # Add run
    cursor.execute("""
        INSERT INTO runs (prompt_id, model_name, response_text, created_at)
        VALUES (?, ?, ?, ?)
    """, (prompt_id, model_name, response_text, datetime.now()))
    
    run_id = cursor.lastrowid
    
    conn.commit()
    conn.close()
    
    print(f"Added run ID: {run_id} for prompt ID: {prompt_id}")
    return run_id


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Add a new LLM run to the database")
    parser.add_argument("--prompt", required=True, help="The prompt/question")
    parser.add_argument("--model", required=True, help="Model name (e.g., gpt-3.5-turbo)")
    parser.add_argument("--response", required=True, help="The model response")
    
    args = parser.parse_args()
    
    add_run(args.prompt, args.model, args.response)
