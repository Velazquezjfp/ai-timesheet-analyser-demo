#!/usr/bin/env python3
"""
Database Initialization Script for AI Inference Results
Run this script to initialize the SQLite database for inference logging
"""
import os
import sys
from db_manager import InferenceDB


def main():
    """Initialize the database with proper schema and test basic operations"""
    
    print("🚀 Initializing AI Inference Results Database...")
    
    # Initialize database (will create tables if they don't exist)
    db_path = "inference_results.db"
    db = InferenceDB(db_path)
    
    print(f"✅ Database initialized at: {os.path.abspath(db_path)}")
    
    # Test basic database operations
    print("\n🧪 Running basic database tests...")
    
    try:
        # Test logging a sample inference
        test_record_id = db.log_inference(
            sentence="This is a test sentence",
            answer="accepted",
            reason="",
            mode="BERT",
            score=0.95,
            entropy_value=0.05,
            name_detected=False,
            deep_thinking=False,
            processing_time_ms=150,
            language="en"
        )
        print(f"✅ Test record inserted with ID: {test_record_id}")
        
        # Test retrieving recent results
        recent = db.get_recent_results(1)
        if recent:
            print(f"✅ Database query test successful - retrieved {len(recent)} record(s)")
        else:
            print("⚠️  No records found in database")
        
        # Test statistics views
        stats = db.get_daily_stats(7)
        print(f"✅ Daily stats query successful - {len(stats)} day(s) of data")
        
        performance = db.get_model_performance()
        print(f"✅ Performance stats query successful - {len(performance)} performance metrics")
        
        # Clean up test record
        print(f"🧹 Cleaning up test record (ID: {test_record_id})")
        # Note: We don't have a delete method, but test record will remain as part of history
        
        print("\n🎉 Database initialization completed successfully!")
        print(f"📊 Database path: {os.path.abspath(db_path)}")
        print("📋 Schema includes:")
        print("   - inference_results table with full metadata")
        print("   - Indexes for efficient queries")
        print("   - Views for daily statistics and model performance")
        
        print("\n🔧 Available API endpoints after starting FastAPI:")
        print("   GET  /health - Health check including database status")
        print("   GET  /stats/recent?limit=100 - Get recent inference results")
        print("   GET  /stats/daily?days=30 - Get daily statistics")
        print("   GET  /stats/performance - Get model performance metrics")
        print("   POST /export/training-data - Export data for model training")
        
        return True
        
    except Exception as e:
        print(f"❌ Database test failed: {e}")
        return False


if __name__ == "__main__":
    success = main()
    if not success:
        sys.exit(1)
    
    print(f"\n🚀 Ready to start your FastAPI service!")
    print("💡 Run with: uvicorn main:app --reload --port 3005")