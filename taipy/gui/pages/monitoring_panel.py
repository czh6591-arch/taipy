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

from __future__ import annotations

from taipy.gui import Page


class MonitoringPanel(Page):
    """业务流程监控面板页面"""

    def create_page(self) -> str:
        return """
<|container|>
    <|layout|columns=1 1|gap=20px|
        <|card|title=场景状态统计|icon=📊|
            <|layout|columns=1 1 1|
                <|metric|value={pending_count}|title=待处理|icon=⏳|color=orange|
                <|metric|value={running_count}|title=运行中|icon=▶️|color=blue|
                <|metric|value={completed_count}|title=已完成|icon=✅|color=green|
            |>
        |>
        <|card|title=流程执行概览|icon=📈|
            <|chart|type=line|x={timestamps}|y={execution_times}|title=执行时间趋势|xlabel=时间|ylabel=时间(秒)|
        |>
    |>
    <|card|title=场景列表|icon=📋|
        <|table|columns=name;status;created_at;updated_at|values={scenarios}|search={search_text}|pagination=5|
            <|column|field=status|render={lambda status: f"<span class='status-badge {status}'>{status}</span>"}|
        |>
    |>
|>

<style>
    .status-badge {
        padding: 4px 8px;
        border-radius: 4px;
        font-size: 12px;
        font-weight: bold;
        color: white;
    }
    .status-badge.PENDING {
        background-color: orange;
    }
    .status-badge.RUNNING {
        background-color: blue;
    }
    .status-badge.COMPLETED {
        background-color: green;
    }
    .status-badge.FAILED {
        background-color: red;
    }
</style>
        """


# 初始化监控面板页面
monitoring_panel = MonitoringPanel()
