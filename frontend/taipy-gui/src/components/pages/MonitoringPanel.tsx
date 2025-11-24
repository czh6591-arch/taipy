/*
 * Copyright 2021-2025 Avaiga Private Limited
 *
 * Licensed under the Apache License, Version 2.0 (the "License"); you may not use this file except in compliance with
 * the License. You may obtain a copy of the License at
 *
 *        http://www.apache.org/licenses/LICENSE-2.0
 *
 * Unless required by applicable law or agreed to in writing, software distributed under the License is distributed on
 * an "AS IS" BASIS, WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied. See the License for the
 * specific language governing permissions and limitations under the License.
 */

import React, { useContext, useEffect, useState } from "react";
import { useLocation } from "react-router";
import axios from "axios";
import { ErrorBoundary } from "react-error-boundary";
import { Helmet } from "react-helmet-async";

import { TaipyContext } from "../../context/taipyContext";
import { getBaseURL } from "../../utils";
import ErrorFallback from "../../utils/ErrorBoundary";
import { Card, CardContent, Typography, Grid, Paper, Table, TableBody, TableCell, TableContainer, TableHead, TableRow, Chip } from "@mui/material";
import { BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer, Area, AreaChart } from "recharts";

interface Scenario {
    name: string;
    status: string;
    created_at: string;
    updated_at: string;
    execution_time: number;
}

interface MonitoringPanelProps {
    path?: string;
    partial?: boolean;
    fromBlock?: boolean;
}

const MonitoringPanel = (props: MonitoringPanelProps) => {
    const { partial, fromBlock } = props;
    const location = useLocation();
    const [scenarios, setScenarios] = useState<Scenario[]>([]);
    const [pendingCount, setPendingCount] = useState(0);
    const [runningCount, setRunningCount] = useState(0);
    const [completedCount, setCompletedCount] = useState(0);
    const [failedCount, setFailedCount] = useState(0);
    const [executionTimes, setExecutionTimes] = useState<{ name: string; time: number }[]>([]);
    const [statusDistribution, setStatusDistribution] = useState<{ name: string; value: number }[]>([]);
    const { state, dispatch } = useContext(TaipyContext);

    const baseURL = getBaseURL();
    const pathname = baseURL == "/" ? location.pathname : location.pathname.replace(baseURL, "/");
    const path = props.path || (state.locations && pathname in state.locations && state.locations[pathname]) || pathname;

    useEffect(() => {
        // Fetch monitoring data from backend
        const fetchMonitoringData = async () => {
            try {
                const response = await axios.get(`taipy-monitoring-data`, { params: { client_id: state.id || "", v: window.taipyVersion } });
                const data = response.data;
                
                setScenarios(data.scenarios);
                setPendingCount(data.pending_count);
                setRunningCount(data.running_count);
                setCompletedCount(data.completed_count);
                setFailedCount(data.failed_count);
                setExecutionTimes(data.execution_times);
                setStatusDistribution(data.status_distribution);
            } catch (error) {
                console.error("Failed to fetch monitoring data:", error);
            }
        };

        fetchMonitoringData();
        // Set up interval to refresh data every 5 seconds
        const interval = setInterval(fetchMonitoringData, 5000);

        return () => clearInterval(interval);
    }, [state.id, path, state.locations, location.pathname, baseURL, partial, fromBlock, dispatch]);

    const getStatusColor = (status: string) => {
        switch (status) {
            case "PENDING":
                return "warning";
            case "RUNNING":
                return "info";
            case "COMPLETED":
                return "success";
            case "FAILED":
                return "error";
            default:
                return "default";
        }
    };

    return (
        <ErrorBoundary FallbackComponent={ErrorFallback}>
            <Helmet>
                <title>业务流程监控面板</title>
            </Helmet>
            <div style={{ padding: "20px" }}>
                <Typography variant="h4" gutterBottom>
                    业务流程监控面板
                </Typography>
                
                {/* 统计卡片 */}
                <Grid container spacing={3} style={{ marginBottom: "20px" }}>
                    <Grid item xs={12} sm={6} md={3}>
                        <Paper elevation={3} style={{ padding: "20px", textAlign: "center", backgroundColor: "#fff3e0" }}>
                            <Typography variant="h6" color="textSecondary" gutterBottom>
                                待处理
                            </Typography>
                            <Typography variant="h4" color="#f57c00">
                                {pendingCount}
                            </Typography>
                        </Paper>
                    </Grid>
                    <Grid item xs={12} sm={6} md={3}>
                        <Paper elevation={3} style={{ padding: "20px", textAlign: "center", backgroundColor: "#e3f2fd" }}>
                            <Typography variant="h6" color="textSecondary" gutterBottom>
                                运行中
                            </Typography>
                            <Typography variant="h4" color="#1976d2">
                                {runningCount}
                            </Typography>
                        </Paper>
                    </Grid>
                    <Grid item xs={12} sm={6} md={3}>
                        <Paper elevation={3} style={{ padding: "20px", textAlign: "center", backgroundColor: "#e8f5e8" }}>
                            <Typography variant="h6" color="textSecondary" gutterBottom>
                                已完成
                            </Typography>
                            <Typography variant="h4" color="#388e3c">
                                {completedCount}
                            </Typography>
                        </Paper>
                    </Grid>
                    <Grid item xs={12} sm={6} md={3}>
                        <Paper elevation={3} style={{ padding: "20px", textAlign: "center", backgroundColor: "#ffebee" }}>
                            <Typography variant="h6" color="textSecondary" gutterBottom>
                                失败
                            </Typography>
                            <Typography variant="h4" color="#d32f2f">
                                {failedCount}
                            </Typography>
                        </Paper>
                    </Grid>
                </Grid>
                
                {/* 图表区域 */}
                <Grid container spacing={3} style={{ marginBottom: "20px" }}>
                    <Grid item xs={12} md={6}>
                        <Card elevation={3}>
                            <CardContent>
                                <Typography variant="h6" gutterBottom>
                                    状态分布
                                </Typography>
                                <ResponsiveContainer width="100%" height={300}>
                                    <BarChart data={statusDistribution}>
                                        <CartesianGrid strokeDasharray="3 3" />
                                        <XAxis dataKey="name" />
                                        <YAxis />
                                        <Tooltip />
                                        <Bar dataKey="value" fill="#1976d2" />
                                    </BarChart>
                                </ResponsiveContainer>
                            </CardContent>
                        </Card>
                    </Grid>
                    <Grid item xs={12} md={6}>
                        <Card elevation={3}>
                            <CardContent>
                                <Typography variant="h6" gutterBottom>
                                    执行时间趋势
                                </Typography>
                                <ResponsiveContainer width="100%" height={300}>
                                    <AreaChart data={executionTimes}>
                                        <CartesianGrid strokeDasharray="3 3" />
                                        <XAxis dataKey="name" />
                                        <YAxis />
                                        <Tooltip />
                                        <Area type="monotone" dataKey="time" stroke="#1976d2" fill="#e3f2fd" />
                                    </AreaChart>
                                </ResponsiveContainer>
                            </CardContent>
                        </Card>
                    </Grid>
                </Grid>
                
                {/* 场景列表 */}
                <Card elevation={3}>
                    <CardContent>
                        <Typography variant="h6" gutterBottom>
                            场景列表
                        </Typography>
                        <TableContainer component={Paper}>
                            <Table>
                                <TableHead>
                                    <TableRow>
                                        <TableCell>场景名称</TableCell>
                                        <TableCell>状态</TableCell>
                                        <TableCell>创建时间</TableCell>
                                        <TableCell>更新时间</TableCell>
                                        <TableCell>执行时间(秒)</TableCell>
                                    </TableRow>
                                </TableHead>
                                <TableBody>
                                    {scenarios.map((scenario, index) => (
                                        <TableRow key={index}>
                                            <TableCell>{scenario.name}</TableCell>
                                            <TableCell>
                                                <Chip label={scenario.status} color={getStatusColor(scenario.status) as 'success' | 'error' | 'warning' | 'info' | 'default'} size="small" />
                                            </TableCell>
                                            <TableCell>{new Date(scenario.created_at).toLocaleString()}</TableCell>
                                            <TableCell>{new Date(scenario.updated_at).toLocaleString()}</TableCell>
                                            <TableCell>{scenario.execution_time.toFixed(2)}</TableCell>
                                        </TableRow>
                                    ))}
                                </TableBody>
                            </Table>
                        </TableContainer>
                    </CardContent>
                </Card>
            </div>
        </ErrorBoundary>
    );
};

export default MonitoringPanel;
