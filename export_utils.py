#!/usr/bin/env python3
"""
Export Utilities for AI Inference Results
Standalone script for exporting data in various formats for analysis and model training
"""
import argparse
import csv
import json
import pandas as pd
from datetime import datetime, timedelta
from db_manager import InferenceDB
import os


def export_to_csv(db: InferenceDB, output_file: str, **filters):
    """Export inference results to CSV format"""
    data = db.export_for_training(**filters)
    
    if not data:
        print("No data found matching the specified filters")
        return
    
    # Convert to DataFrame for easy CSV export
    df = pd.DataFrame(data)
    df.to_csv(output_file, index=False)
    print(f"✅ Exported {len(data)} records to {output_file}")


def export_for_bert_training(db: InferenceDB, output_file: str, **filters):
    """Export data in format suitable for BERT fine-tuning"""
    data = db.export_for_training(**filters)
    
    if not data:
        print("No data found matching the specified filters")
        return
    
    # Format for BERT: sentence, label (0=rejected, 1=accepted)
    bert_data = []
    for record in data:
        label = 1 if record['answer'] == 'accepted' else 0
        bert_data.append({
            'sentence': record['sentence'],
            'label': label,
            'score': record.get('score'),
            'mode': record['mode'],
            'timestamp': record['timestamp']
        })
    
    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(bert_data, f, indent=2, ensure_ascii=False, default=str)
    
    print(f"✅ Exported {len(bert_data)} records for BERT training to {output_file}")
    print(f"📊 Distribution: {sum(1 for x in bert_data if x['label'] == 1)} accepted, {sum(1 for x in bert_data if x['label'] == 0)} rejected")


def export_performance_analysis(db: InferenceDB, output_file: str, days: int = 30):
    """Export comprehensive performance analysis"""
    analysis = {
        'export_date': datetime.now().isoformat(),
        'period_days': days,
        'daily_stats': db.get_daily_stats(days),
        'model_performance': db.get_model_performance(),
        'recent_samples': db.get_recent_results(50)
    }
    
    # Add summary statistics
    recent_data = db.export_for_training(
        start_date=(datetime.now() - timedelta(days=days)).strftime('%Y-%m-%d')
    )
    
    if recent_data:
        total_inferences = len(recent_data)
        accepted_count = sum(1 for x in recent_data if x['answer'] == 'accepted')
        rejected_count = total_inferences - accepted_count
        bert_count = sum(1 for x in recent_data if x['mode'] == 'BERT')
        llm_count = total_inferences - bert_count
        
        analysis['summary'] = {
            'total_inferences': total_inferences,
            'accepted_count': accepted_count,
            'rejected_count': rejected_count,
            'acceptance_rate': accepted_count / total_inferences if total_inferences > 0 else 0,
            'bert_usage': bert_count / total_inferences if total_inferences > 0 else 0,
            'llm_usage': llm_count / total_inferences if total_inferences > 0 else 0,
            'average_score': sum(x.get('score', 0) or 0 for x in recent_data if x.get('score')) / 
                           len([x for x in recent_data if x.get('score')]) if any(x.get('score') for x in recent_data) else 0
        }
    else:
        analysis['summary'] = {'message': 'No data available for the specified period'}
    
    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(analysis, f, indent=2, ensure_ascii=False, default=str)
    
    print(f"✅ Performance analysis exported to {output_file}")
    if 'total_inferences' in analysis['summary']:
        print(f"📊 Period: {days} days, Total: {analysis['summary']['total_inferences']} inferences")
        print(f"📈 Acceptance rate: {analysis['summary']['acceptance_rate']:.2%}")
        print(f"🤖 BERT usage: {analysis['summary']['bert_usage']:.2%}, LLM usage: {analysis['summary']['llm_usage']:.2%}")


def main():
    """Main export utility function"""
    parser = argparse.ArgumentParser(description="Export AI inference results in various formats")
    
    parser.add_argument('--format', choices=['json', 'csv', 'bert', 'analysis'], 
                       default='json', help='Export format')
    parser.add_argument('--output', '-o', required=True, help='Output file path')
    parser.add_argument('--start-date', help='Start date (YYYY-MM-DD)')
    parser.add_argument('--end-date', help='End date (YYYY-MM-DD)')
    parser.add_argument('--answer-filter', choices=['accepted', 'rejected'], 
                       help='Filter by answer type')
    parser.add_argument('--days', type=int, default=30, 
                       help='Number of days for analysis export (default: 30)')
    parser.add_argument('--db-path', default='inference_results.db', 
                       help='Database path (default: inference_results.db)')
    
    args = parser.parse_args()
    
    # Check if database exists
    if not os.path.exists(args.db_path):
        print(f"❌ Database not found: {args.db_path}")
        print("💡 Run init_database.py first to create the database")
        return 1
    
    # Initialize database connection
    db = InferenceDB(args.db_path)
    
    print(f"📊 Exporting data in {args.format} format...")
    
    try:
        if args.format == 'csv':
            export_to_csv(db, args.output,
                         start_date=args.start_date,
                         end_date=args.end_date,
                         answer_filter=args.answer_filter)
        
        elif args.format == 'bert':
            export_for_bert_training(db, args.output,
                                    start_date=args.start_date,
                                    end_date=args.end_date,
                                    answer_filter=args.answer_filter)
        
        elif args.format == 'analysis':
            export_performance_analysis(db, args.output, args.days)
        
        else:  # json format
            filepath = db.export_to_json(args.output,
                                       start_date=args.start_date,
                                       end_date=args.end_date,
                                       answer_filter=args.answer_filter)
            print(f"✅ JSON export completed: {filepath}")
        
        return 0
        
    except Exception as e:
        print(f"❌ Export failed: {e}")
        return 1


if __name__ == "__main__":
    import sys
    
    # Install pandas if not available (for CSV export)
    try:
        import pandas as pd
    except ImportError:
        print("📦 Installing pandas for CSV export support...")
        import subprocess
        subprocess.check_call([sys.executable, '-m', 'pip', 'install', 'pandas'])
        import pandas as pd
    
    exit_code = main()
    sys.exit(exit_code)