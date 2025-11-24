# Copyright 2021-2025 Avaiga Private Limited
#
# Licensed under the Apache License, Version 2.0 (the "License"); you may not use this file except in compliance with
# the License. You may obtain a copy of the License at
#
#        http://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software distributed under the License is distributed on
# an "AS IS" BASIS, WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied. See the License for the
# specific language governing permissions and limitations under the License.

import json
from datetime import datetime, timedelta
from flask import Blueprint, request, jsonify
from taipy.gui import Gui
from taipy.gui.server import Server
from taipy.core import Core
from taipy.core.scenario._scenario_manager import _ScenarioManager
from taipy.core.job._job_manager import _JobManager
from taipy.core.job.job import Job

monitoring_bp = Blueprint('monitoring', __name__)

@monitoring_bp.route('/taipy-monitoring-data', methods=['GET'])
def get_monitoring_data():
    try:
        # Get client ID from request
        client_id = request.args.get('client_id', '')
        
        # Get all scenarios
        scenario_manager = _ScenarioManager()
        scenarios = scenario_manager._get_all()
        
        # Get all jobs
        job_manager = _JobManager()
        jobs = job_manager._get_all()
        
        # Calculate statistics
        pending_count = 0
        running_count = 0
        completed_count = 0
        failed_count = 0
        
        scenario_data = []
        execution_times = []
        
        for scenario in scenarios:
            # Get the latest job for this scenario
            scenario_jobs = [job for job in jobs if job.task.scenario_id == scenario.id]
            latest_job = None
            execution_time = 0
            
            if scenario_jobs:
                latest_job = max(scenario_jobs, key=lambda job: job.creation_date)
                if latest_job.start_date and latest_job.end_date:
                    execution_time = (latest_job.end_date - latest_job.start_date).total_seconds()
            
            # Determine scenario status based on latest job
            if latest_job:
                status = latest_job.status
                if status == 'PENDING':
                    pending_count += 1
                elif status == 'RUNNING':
                    running_count += 1
                elif status == 'COMPLETED':
                    completed_count += 1
                elif status == 'FAILED':
                    failed_count += 1
            else:
                status = 'PENDING'
                pending_count += 1
            
            # Add scenario data
            scenario_data.append({
                'name': scenario.name,
                'status': status,
                'created_at': scenario.creation_date.isoformat() if scenario.creation_date else '',
                'updated_at': scenario.last_edit_date.isoformat() if scenario.last_edit_date else '',
                'execution_time': execution_time
            })
            
            # Add execution time data for charts
            if execution_time > 0:
                execution_times.append({
                    'name': scenario.name,
                    'time': execution_time
                })
        
        # Create status distribution data
        status_distribution = [
            {'name': '待处理', 'value': pending_count},
            {'name': '运行中', 'value': running_count},
            {'name': '已完成', 'value': completed_count},
            {'name': '失败', 'value': failed_count}
        ]
        
        # Sort scenarios by updated date
        scenario_data.sort(key=lambda x: x['updated_at'], reverse=True)
        
        # Limit to 10 most recent scenarios
        recent_scenarios = scenario_data[:10]
        
        # Prepare response
        response = {
            'scenarios': recent_scenarios,
            'pending_count': pending_count,
            'running_count': running_count,
            'completed_count': completed_count,
            'failed_count': failed_count,
            'execution_times': execution_times[:10],  # Limit to 10 for chart
            'status_distribution': status_distribution
        }
        
        return jsonify(response)
    except Exception as e:
        print(f"Error getting monitoring data: {e}")
        return jsonify({'error': str(e)}), 500

@monitoring_bp.route('/taipy-monitoring-scenario/<scenario_id>', methods=['GET'])
def get_scenario_details(scenario_id):
    try:
        # Get scenario details
        scenario_manager = _ScenarioManager()
        scenario = scenario_manager._get(scenario_id)
        
        if not scenario:
            return jsonify({'error': 'Scenario not found'}), 404
        
        # Get all jobs for this scenario
        job_manager = _JobManager()
        jobs = job_manager._get_all()
        scenario_jobs = [job for job in jobs if job.task.scenario_id == scenario.id]
        
        # Calculate execution statistics
        total_executions = len(scenario_jobs)
        successful_executions = len([job for job in scenario_jobs if job.status == 'COMPLETED'])
        failed_executions = len([job for job in scenario_jobs if job.status == 'FAILED'])
        
        # Get average execution time
        avg_execution_time = 0
        if successful_executions > 0:
            total_time = sum([(job.end_date - job.start_date).total_seconds() 
                            for job in scenario_jobs 
                            if job.status == 'COMPLETED' and job.start_date and job.end_date])
            avg_execution_time = total_time / successful_executions
        
        # Prepare response
        response = {
            'scenario': {
                'id': scenario.id,
                'name': scenario.name,
                'description': scenario.description,
                'creation_date': scenario.creation_date.isoformat() if scenario.creation_date else '',
                'last_edit_date': scenario.last_edit_date.isoformat() if scenario.last_edit_date else '',
                'owner_id': scenario.owner_id,
                'properties': scenario.properties
            },
            'statistics': {
                'total_executions': total_executions,
                'successful_executions': successful_executions,
                'failed_executions': failed_executions,
                'success_rate': (successful_executions / total_executions * 100) if total_executions > 0 else 0,
                'avg_execution_time': avg_execution_time
            },
            'jobs': [{
                'id': job.id,
                'status': job.status,
                'creation_date': job.creation_date.isoformat() if job.creation_date else '',
                'start_date': job.start_date.isoformat() if job.start_date else '',
                'end_date': job.end_date.isoformat() if job.end_date else '',
                'task_name': job.task.name,
                'task_id': job.task.id
            } for job in scenario_jobs]
        }
        
        return jsonify(response)
    except Exception as e:
        print(f"Error getting scenario details: {e}")
        return jsonify({'error': str(e)}), 500

@monitoring_bp.route('/taipy-monitoring-job/<job_id>', methods=['GET'])
def get_job_details(job_id):
    try:
        # Get job details
        job_manager = _JobManager()
        job = job_manager._get(job_id)
        
        if not job:
            return jsonify({'error': 'Job not found'}), 404
        
        # Prepare response
        response = {
            'job': {
                'id': job.id,
                'status': job.status,
                'creation_date': job.creation_date.isoformat() if job.creation_date else '',
                'start_date': job.start_date.isoformat() if job.start_date else '',
                'end_date': job.end_date.isoformat() if job.end_date else '',
                'task_name': job.task.name,
                'task_id': job.task.id,
                'scenario_id': job.task.scenario_id,
                'submitter_id': job.submitter_id,
                'logs': job.logs
            }
        }
        
        return jsonify(response)
    except Exception as e:
        print(f"Error getting job details: {e}")
        return jsonify({'error': str(e)}), 500
