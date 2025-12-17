import { useState, useEffect } from 'react';
import { Layout, Menu, Card, Row, Col, Spin, Tabs, Typography, Empty, Button, Radio, Statistic, Table, Tag } from 'antd';
import { DashboardOutlined, CheckCircleOutlined, DownloadOutlined, TeamOutlined, EyeOutlined, BulbOutlined, SwapOutlined } from '@ant-design/icons';
import ReactECharts from 'echarts-for-react';
import axios from 'axios';
import './App.css';
import AgentWhiteboxView from './components/AgentWhiteboxView';
import DecisionTraceView from './components/DecisionTraceView';
import AgentComparisonView from './components/AgentComparisonView';

const { Header, Sider, Content } = Layout;
const { Title, Paragraph } = Typography;

function App() {
  const [data, setData] = useState(null);
  const [phillipsData, setPhillipsData] = useState(null);
  const [okunData, setOkunData] = useState(null);
  const [loading, setLoading] = useState(true);
  const [currentView, setCurrentView] = useState('overview');

  useEffect(() => {
    loadAllData();
  }, []);

  const loadAllData = async () => {
    try {
      const [simData, phillips, okun] = await Promise.all([
        axios.get('http://localhost:5002/api/simulation-data'),
        axios.get('http://localhost:5002/api/relationship?type=phillips'),
        axios.get('http://localhost:5002/api/relationship?type=okun')
      ]);

      setData(simData.data);
      setPhillipsData(phillips.data);
      setOkunData(okun.data);
    } catch (error) {
      console.error('加载数据失败:', error);
      alert('加载数据失败,请确保后端服务正在运行在5002端口');
    } finally {
      setLoading(false);
    }
  };

  if (loading) {
    return (
      <div style={{ display: 'flex', justifyContent: 'center', alignItems: 'center', height: '100vh' }}>
        <Spin size="large" tip="加载数据中..." />
      </div>
    );
  }

  if (!data) {
    return <div style={{ padding: 50 }}>无数据</div>;
  }

  // 概览视图 - GDP增长率分析和CPI分析
  const OverviewView = () => {
    const { metrics } = data;
    const monthly = metrics.monthly;
    const [viewMode, setViewMode] = useState('monthly'); // 'monthly' 或 'cumulative'
    const [cpiViewMode, setCpiViewMode] = useState('absolute'); // 'absolute' 或 'growth'
    const [taxViewMode, setTaxViewMode] = useState('monthly'); // 'monthly' 或 'cumulative'

    // 计算总的GDP增长率变化（最终 - 最初）
    const totalGdpChange = monthly.length > 0
      ? (monthly[monthly.length - 1].gdp_growth_rate - monthly[0].gdp_growth_rate).toFixed(2)
      : 0;

    // 计算当月GDP增长率（每月与上月对比）
    const monthlyGdpData = monthly.map((m, index) => {
      if (index === 0) {
        return { timestep: m.timestep, value: 0 }; // 第一个月没有上月数据，设为0
      }
      const change = m.gdp_growth_rate - monthly[index - 1].gdp_growth_rate;
      return { timestep: m.timestep, value: change };
    });

    // 计算累计GDP指数（基期=100，永远非负）
    // 使用环比增长率逐月复合计算GDP指数
    const gdpIndexData = [];
    let currentIndex = 100; // 第1月基期指数=100

    for (let i = 0; i < monthly.length; i++) {
      if (i === 0) {
        // 第1月：基期指数为100
        gdpIndexData.push({
          timestep: monthly[i].timestep,
          value: 100,
          growthRate: monthly[i].gdp_growth_rate
        });
      } else {
        // 后续月份：根据环比增长率计算
        // GDP指数_t = GDP指数_(t-1) × (1 + 环比增长率 / 100)
        const growthRate = monthly[i].gdp_growth_rate;
        currentIndex = currentIndex * (1 + growthRate / 100);

        gdpIndexData.push({
          timestep: monthly[i].timestep,
          value: currentIndex,
          growthRate: growthRate
        });
      }
    }

    // 累计数据使用GDP指数
    const cumulativeGdpData = gdpIndexData;

    // 根据视图模式选择数据
    const currentData = viewMode === 'monthly' ? monthlyGdpData : cumulativeGdpData;

    // 下载CSV功能
    const downloadCSV = () => {
      const headers = viewMode === 'monthly'
        ? ['月份', 'GDP增长率变化(%)']
        : ['月份', 'GDP指数(基期=100)', '环比增长率(%)'];

      const csvContent = [
        headers.join(','),
        ...currentData.map((d, idx) => {
          if (viewMode === 'monthly') {
            return `第${idx + 1}月,${d.value.toFixed(4)}`;
          } else {
            return `第${idx + 1}月,${d.value.toFixed(2)},${d.growthRate.toFixed(2)}`;
          }
        })
      ].join('\n');

      const blob = new Blob(['\ufeff' + csvContent], { type: 'text/csv;charset=utf-8;' });
      const link = document.createElement('a');
      const url = URL.createObjectURL(blob);
      link.setAttribute('href', url);
      link.setAttribute('download', `GDP_${viewMode === 'monthly' ? '当月变化' : '累计指数'}_${new Date().toISOString().slice(0, 10)}.csv`);
      link.style.visibility = 'hidden';
      document.body.appendChild(link);
      link.click();
      document.body.removeChild(link);
    };

    // 折线图配置
    const gdpChartOption = {
      title: {
        text: viewMode === 'monthly' ? 'GDP增长率 - 当月变化' : 'GDP累计指数（基期=100）',
        left: 'center'
      },
      tooltip: {
        trigger: 'axis',
        formatter: (params) => {
          const point = params[0];
          if (viewMode === 'monthly') {
            return `第${point.name}月<br/>变化: ${point.value.toFixed(4)}%`;
          } else {
            const dataPoint = cumulativeGdpData[point.dataIndex];
            return `第${point.name}月<br/>GDP指数: ${point.value.toFixed(2)}<br/>环比增长率: ${dataPoint.growthRate.toFixed(2)}%`;
          }
        }
      },
      xAxis: {
        type: 'category',
        data: currentData.map((d, idx) => `第${idx + 1}月`),
        name: '月份',
        nameLocation: 'middle',
        nameGap: 30
      },
      yAxis: {
        type: 'value',
        name: viewMode === 'monthly' ? 'GDP增长率变化(%)' : 'GDP指数（基期=100）',
        nameLocation: 'middle',
        nameGap: 50,
        axisLabel: {
          formatter: viewMode === 'monthly' ? '{value}%' : '{value}'
        }
      },
      series: [
        {
          name: 'GDP增长率变化',
          type: 'line',
          data: currentData.map(d => d.value),
          smooth: true,
          itemStyle: { color: '#52c41a' },
          lineStyle: { width: 3 },
          areaStyle: {
            color: {
              type: 'linear',
              x: 0,
              y: 0,
              x2: 0,
              y2: 1,
              colorStops: [
                { offset: 0, color: 'rgba(82, 196, 26, 0.3)' },
                { offset: 1, color: 'rgba(82, 196, 26, 0.05)' }
              ]
            }
          }
        }
      ],
      grid: { left: 80, right: 50, top: 80, bottom: 60 }
    };

    return (
      <div>
        <Title level={2}>📊 GDP增长率分析</Title>

        {/* GDP增长率总变化 */}
        <Row gutter={16} style={{ marginBottom: 24 }}>
          <Col span={12}>
            <Card>
              <Statistic
                title="GDP增长率总变化（模拟期间）"
                value={totalGdpChange}
                suffix="%"
                precision={2}
                valueStyle={{ color: parseFloat(totalGdpChange) >= 0 ? '#52c41a' : '#ff4d4f' }}
                prefix={parseFloat(totalGdpChange) >= 0 ? '↑' : '↓'}
              />
              <Paragraph type="secondary" style={{ marginTop: 8 }}>
                从第1月到第{monthly.length}月的GDP增长率变化
              </Paragraph>
            </Card>
          </Col>
          <Col span={12}>
            <Card>
              <div style={{ padding: '8px 0' }}>
                <Title level={5} style={{ marginBottom: 16 }}>GDP增长率趋势解读</Title>
                <Paragraph style={{ fontSize: '14px', marginBottom: 0 }}>
                  {(() => {
                    const gdpGrowthRates = monthly.map(m => m.gdp_growth_rate).filter((_, idx) => idx > 0);
                    const maxGrowth = Math.max(...gdpGrowthRates);
                    const minGrowth = Math.min(...gdpGrowthRates);
                    const maxGrowthMonth = gdpGrowthRates.indexOf(maxGrowth) + 1;
                    const minGrowthMonth = gdpGrowthRates.indexOf(minGrowth) + 1;
                    const avgGrowth = gdpGrowthRates.reduce((a, b) => a + b, 0) / gdpGrowthRates.length;

                    let trend = '';
                    if (avgGrowth > 2) {
                      trend = 'GDP增长率整体保持较高水平，经济扩张强劲';
                    } else if (avgGrowth > 0) {
                      trend = 'GDP增长率整体平稳，经济温和增长';
                    } else if (avgGrowth > -2) {
                      trend = 'GDP增长率整体略有下降，经济增速放缓';
                    } else {
                      trend = 'GDP增长率整体呈下降趋势，经济面临收缩压力';
                    }

                    let volatility = '';
                    const gdpRange = maxGrowth - minGrowth;
                    if (gdpRange > 15) {
                      volatility = '波动幅度较大';
                    } else if (gdpRange > 8) {
                      volatility = '波动适中';
                    } else {
                      volatility = '波动较小';
                    }

                    return `在过去的${monthly.length}个月中，GDP增长率从${monthly[0].gdp_growth_rate.toFixed(2)}%变化至${monthly[monthly.length - 1].gdp_growth_rate.toFixed(2)}%，累计变化${totalGdpChange}%。平均增长率为${avgGrowth.toFixed(2)}%，${trend}。GDP增长率最高点出现在第${maxGrowthMonth + 1}月（${maxGrowth.toFixed(2)}%），最低点出现在第${minGrowthMonth + 1}月（${minGrowth.toFixed(2)}%），${volatility}。`;
                  })()}
                </Paragraph>
              </div>
            </Card>
          </Col>
        </Row>

        {/* GDP增长率折线图 */}
        <Card>
          <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: 16 }}>
            <Title level={4} style={{ margin: 0 }}>GDP增长率趋势</Title>
            <div style={{ display: 'flex', gap: 16 }}>
              <Radio.Group value={viewMode} onChange={(e) => setViewMode(e.target.value)} buttonStyle="solid">
                <Radio.Button value="monthly">当月</Radio.Button>
                <Radio.Button value="cumulative">累计</Radio.Button>
              </Radio.Group>
              <Button
                type="primary"
                icon={<DownloadOutlined />}
                onClick={downloadCSV}
              >
                下载CSV
              </Button>
            </div>
          </div>

          <ReactECharts option={gdpChartOption} style={{ height: 450 }} />

          <div style={{ padding: '16px 20px', background: '#fafafa', marginTop: 16, borderRadius: 4 }}>
            <Paragraph>
              <strong>说明：</strong><br />
              • <strong>当月</strong>：显示每月相对于上月的GDP增长率变化<br />
              • <strong>累计</strong>：显示GDP累计指数，以第1月为基期（基期=100）<br />
              &nbsp;&nbsp;- 计算公式：GDP指数_t = GDP指数_(t-1) × (1 + 环比增长率 / 100)<br />
              &nbsp;&nbsp;- 第1月（基期）指数 = 100<br />
              &nbsp;&nbsp;- 指数 &gt; 100 表示GDP高于基期水平<br />
              &nbsp;&nbsp;- 指数 &lt; 100 表示GDP低于基期水平<br />
              &nbsp;&nbsp;- 指数永远为正数，反映GDP的实际规模变化<br />
              • 点击右上角的"下载CSV"按钮可导出当前视图的数据
            </Paragraph>
          </div>
        </Card>

        {/* CPI分析 */}
        <Title level={2} style={{ marginTop: 48 }}>📊 CPI（消费者价格指数）分析</Title>

        {/* CPI总变化 */}
        <Row gutter={16} style={{ marginBottom: 24 }}>
          <Col span={12}>
            <Card>
              <Statistic
                title="CPI总变化（模拟期间）"
                value={(monthly[monthly.length - 1].cpi - monthly[0].cpi).toFixed(2)}
                precision={2}
                valueStyle={{ color: (monthly[monthly.length - 1].cpi - monthly[0].cpi) >= 0 ? '#ff7875' : '#52c41a' }}
                prefix={(monthly[monthly.length - 1].cpi - monthly[0].cpi) >= 0 ? '↑' : '↓'}
              />
              <Paragraph type="secondary" style={{ marginTop: 8 }}>
                从第1月（{monthly[0].cpi.toFixed(2)}）到第{monthly.length}月（{monthly[monthly.length - 1].cpi.toFixed(2)}）的CPI变化
              </Paragraph>
            </Card>
          </Col>
          <Col span={12}>
            <Card>
              <div style={{ padding: '8px 0' }}>
                <Title level={5} style={{ marginBottom: 16 }}>CPI趋势解读</Title>
                <Paragraph style={{ fontSize: '14px', marginBottom: 0 }}>
                  {(() => {
                    const cpiChange = monthly[monthly.length - 1].cpi - monthly[0].cpi;
                    const cpiGrowthRates = monthly.map(m => m.cpi_growth_rate).filter((_, idx) => idx > 0);
                    const maxGrowth = Math.max(...cpiGrowthRates);
                    const minGrowth = Math.min(...cpiGrowthRates);
                    const maxGrowthMonth = cpiGrowthRates.indexOf(maxGrowth) + 1;
                    const minGrowthMonth = cpiGrowthRates.indexOf(minGrowth) + 1;

                    let trend = '';
                    if (cpiChange > 2) {
                      trend = 'CPI整体呈上升趋势，通胀压力上升';
                    } else if (cpiChange < -2) {
                      trend = 'CPI整体呈下降趋势，价格增长放缓';
                    } else {
                      trend = 'CPI整体波动平稳，通胀趋缓';
                    }

                    return `在过去的${monthly.length}个月中，CPI从${monthly[0].cpi.toFixed(2)}${cpiChange >= 0 ? '上升' : '下降'}至${monthly[monthly.length - 1].cpi.toFixed(2)}，累计${cpiChange >= 0 ? '上涨' : '下降'}约${Math.abs(cpiChange).toFixed(2)}点（${((cpiChange / monthly[0].cpi) * 100).toFixed(2)}%）。${trend}。CPI增长率最高点出现在第${maxGrowthMonth + 1}月（环比+${maxGrowth.toFixed(2)}%），最低点出现在第${minGrowthMonth + 1}月（环比${minGrowth.toFixed(2)}%）。`;
                  })()}
                </Paragraph>
              </div>
            </Card>
          </Col>
        </Row>

        {/* CPI折线图 */}
        <Card>
          <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: 16 }}>
            <Title level={4} style={{ margin: 0 }}>CPI趋势图</Title>
            <div style={{ display: 'flex', gap: 16 }}>
              <Radio.Group value={cpiViewMode} onChange={(e) => setCpiViewMode(e.target.value)} buttonStyle="solid">
                <Radio.Button value="absolute">绝对值</Radio.Button>
                <Radio.Button value="growth">增长率</Radio.Button>
              </Radio.Group>
              <Button
                type="primary"
                icon={<DownloadOutlined />}
                onClick={() => {
                  const headers = cpiViewMode === 'absolute'
                    ? ['月份', 'CPI绝对值']
                    : ['月份', 'CPI增长率(%)'];

                  const csvContent = [
                    headers.join(','),
                    ...monthly.map((m, idx) => {
                      if (cpiViewMode === 'absolute') {
                        return `第${idx + 1}月,${m.cpi.toFixed(2)}`;
                      } else {
                        return `第${idx + 1}月,${m.cpi_growth_rate.toFixed(2)}`;
                      }
                    })
                  ].join('\n');

                  const blob = new Blob(['\ufeff' + csvContent], { type: 'text/csv;charset=utf-8;' });
                  const link = document.createElement('a');
                  const url = URL.createObjectURL(blob);
                  link.setAttribute('href', url);
                  link.setAttribute('download', `CPI_${cpiViewMode === 'absolute' ? '绝对值' : '增长率'}_${new Date().toISOString().slice(0, 10)}.csv`);
                  link.style.visibility = 'hidden';
                  document.body.appendChild(link);
                  link.click();
                  document.body.removeChild(link);
                }}
              >
                下载CSV
              </Button>
            </div>
          </div>

          <ReactECharts
            option={{
              title: {
                text: cpiViewMode === 'absolute' ? 'CPI 绝对值走势' : 'CPI 增长率走势',
                left: 'center'
              },
              tooltip: {
                trigger: 'axis',
                formatter: (params) => {
                  const point = params[0];
                  if (cpiViewMode === 'absolute') {
                    return `第${point.name}月<br/>CPI: ${point.value.toFixed(2)}`;
                  } else {
                    return `第${point.name}月<br/>增长率: ${point.value.toFixed(2)}%`;
                  }
                }
              },
              xAxis: {
                type: 'category',
                data: monthly.map((m, idx) => `第${idx + 1}月`),
                name: '月份',
                nameLocation: 'middle',
                nameGap: 30
              },
              yAxis: {
                type: 'value',
                name: cpiViewMode === 'absolute' ? 'CPI绝对值' : 'CPI增长率(%)',
                nameLocation: 'middle',
                nameGap: 50,
                axisLabel: {
                  formatter: cpiViewMode === 'absolute' ? '{value}' : '{value}%'
                }
              },
              series: [
                {
                  name: cpiViewMode === 'absolute' ? 'CPI' : 'CPI增长率',
                  type: 'line',
                  data: cpiViewMode === 'absolute'
                    ? monthly.map(m => m.cpi)
                    : monthly.map(m => m.cpi_growth_rate),
                  smooth: true,
                  itemStyle: { color: cpiViewMode === 'absolute' ? '#1890ff' : '#ff7875' },
                  lineStyle: { width: 3 },
                  areaStyle: {
                    color: {
                      type: 'linear',
                      x: 0,
                      y: 0,
                      x2: 0,
                      y2: 1,
                      colorStops: cpiViewMode === 'absolute'
                        ? [
                            { offset: 0, color: 'rgba(24, 144, 255, 0.3)' },
                            { offset: 1, color: 'rgba(24, 144, 255, 0.05)' }
                          ]
                        : [
                            { offset: 0, color: 'rgba(255, 120, 117, 0.3)' },
                            { offset: 1, color: 'rgba(255, 120, 117, 0.05)' }
                          ]
                    }
                  }
                }
              ],
              grid: { left: 80, right: 50, top: 80, bottom: 60 }
            }}
            style={{ height: 450 }}
          />

          <div style={{ padding: '16px 20px', background: '#fafafa', marginTop: 16, borderRadius: 4 }}>
            <Paragraph>
              <strong>说明：</strong><br />
              • <strong>绝对值</strong>：显示每月的CPI实际值（基期为第1月=100）<br />
              • <strong>增长率</strong>：显示CPI的环比增长率（与上月对比）<br />
              &nbsp;&nbsp;- 计算公式：CPI增长率 = (本期CPI - 上期CPI) / 上期CPI × 100%<br />
              &nbsp;&nbsp;- 第1月增长率为 0%<br />
              &nbsp;&nbsp;- 增长率 &gt; 0 表示物价上涨（通胀）<br />
              &nbsp;&nbsp;- 增长率 &lt; 0 表示物价下降（通缩）<br />
              • 点击右上角的"下载CSV"按钮可导出当前视图的数据
            </Paragraph>
          </div>
        </Card>

        {/* 利率分析 */}
        <Title level={2} style={{ marginTop: 48 }}>📊 利率分析</Title>

        {/* 最新利率显示 */}
        <Row gutter={16} style={{ marginBottom: 24 }}>
          <Col span={12}>
            <Card>
              <Statistic
                title="最新利率（模拟期末）"
                value={(data.environment.timeseries[data.environment.timeseries.length - 1].interest_rate * 100).toFixed(2)}
                suffix="%"
                precision={2}
                valueStyle={{ color: '#722ed1' }}
              />
              <Paragraph type="secondary" style={{ marginTop: 8 }}>
                第{data.environment.timeseries.length}月的利率水平
              </Paragraph>
            </Card>
          </Col>
          <Col span={12}>
            <Card>
              <div style={{ padding: '8px 0' }}>
                <Title level={5} style={{ marginBottom: 16 }}>利率趋势解读</Title>
                <Paragraph style={{ fontSize: '14px', marginBottom: 0 }}>
                  {(() => {
                    const interestRates = data.environment.timeseries.map(ts => ts.interest_rate * 100);
                    const firstRate = interestRates[0];
                    const lastRate = interestRates[interestRates.length - 1];
                    const rateChange = lastRate - firstRate;
                    const maxRate = Math.max(...interestRates);
                    const minRate = Math.min(...interestRates);
                    const maxRateMonth = interestRates.indexOf(maxRate);
                    const minRateMonth = interestRates.indexOf(minRate);
                    const avgRate = interestRates.reduce((a, b) => a + b, 0) / interestRates.length;

                    let trend = '';
                    if (rateChange > 0.5) {
                      trend = '利率整体呈上升趋势，货币政策趋于紧缩，可能抑制投资和消费';
                    } else if (rateChange < -0.5) {
                      trend = '利率整体呈下降趋势，货币政策趋于宽松，可能刺激经济活动';
                    } else {
                      trend = '利率整体保持稳定，货币政策相对中性';
                    }

                    let volatility = '';
                    const rateRange = maxRate - minRate;
                    if (rateRange > 2) {
                      volatility = '波动幅度较大，货币政策调整频繁';
                    } else if (rateRange > 1) {
                      volatility = '波动适中，货币政策有所调整';
                    } else {
                      volatility = '波动较小，货币政策相对稳定';
                    }

                    let policyStance = '';
                    if (avgRate > 7) {
                      policyStance = '平均利率水平较高，货币政策偏紧';
                    } else if (avgRate > 4) {
                      policyStance = '平均利率处于中等水平，货币政策适度';
                    } else {
                      policyStance = '平均利率水平较低，货币政策偏松';
                    }

                    return `在过去的${data.environment.timeseries.length}个月中，利率从${firstRate.toFixed(2)}%${rateChange >= 0 ? '上升' : '下降'}至${lastRate.toFixed(2)}%，累计变化${rateChange.toFixed(2)}个百分点。${trend}。利率最高点出现在第${maxRateMonth + 1}月（${maxRate.toFixed(2)}%），最低点出现在第${minRateMonth + 1}月（${minRate.toFixed(2)}%），${volatility}。平均利率为${avgRate.toFixed(2)}%，${policyStance}。`;
                  })()}
                </Paragraph>
              </div>
            </Card>
          </Col>
        </Row>

        {/* 利率折线图 */}
        <Card>
          <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: 16 }}>
            <Title level={4} style={{ margin: 0 }}>利率趋势图</Title>
            <Button
              type="primary"
              icon={<DownloadOutlined />}
              onClick={() => {
                const headers = ['月份', '利率(%)'];
                const csvContent = [
                  headers.join(','),
                  ...data.environment.timeseries.map((ts, idx) =>
                    `第${idx + 1}月,${(ts.interest_rate * 100).toFixed(4)}`
                  )
                ].join('\n');

                const blob = new Blob(['\ufeff' + csvContent], { type: 'text/csv;charset=utf-8;' });
                const link = document.createElement('a');
                const url = URL.createObjectURL(blob);
                link.setAttribute('href', url);
                link.setAttribute('download', `利率_${new Date().toISOString().slice(0, 10)}.csv`);
                link.style.visibility = 'hidden';
                document.body.appendChild(link);
                link.click();
                document.body.removeChild(link);
              }}
            >
              下载CSV
            </Button>
          </div>

          <ReactECharts
            option={{
              title: {
                text: '利率走势',
                left: 'center'
              },
              tooltip: {
                trigger: 'axis',
                formatter: (params) => {
                  const point = params[0];
                  return `第${point.name}月<br/>利率: ${point.value.toFixed(4)}%`;
                }
              },
              xAxis: {
                type: 'category',
                data: data.environment.timeseries.map((ts, idx) => `第${idx + 1}月`),
                name: '月份',
                nameLocation: 'middle',
                nameGap: 30
              },
              yAxis: {
                type: 'value',
                name: '利率(%)',
                nameLocation: 'middle',
                nameGap: 50,
                axisLabel: {
                  formatter: '{value}%'
                }
              },
              series: [
                {
                  name: '利率',
                  type: 'line',
                  data: data.environment.timeseries.map(ts => (ts.interest_rate * 100)),
                  smooth: true,
                  itemStyle: { color: '#722ed1' },
                  lineStyle: { width: 3 },
                  areaStyle: {
                    color: {
                      type: 'linear',
                      x: 0,
                      y: 0,
                      x2: 0,
                      y2: 1,
                      colorStops: [
                        { offset: 0, color: 'rgba(114, 46, 209, 0.3)' },
                        { offset: 1, color: 'rgba(114, 46, 209, 0.05)' }
                      ]
                    }
                  }
                }
              ],
              grid: { left: 80, right: 50, top: 80, bottom: 60 }
            }}
            style={{ height: 450 }}
          />

          <div style={{ padding: '16px 20px', background: '#fafafa', marginTop: 16, borderRadius: 4 }}>
            <Paragraph>
              <strong>说明：</strong><br />
              • 利率数据来源于环境变量中的 interest_rate 字段<br />
              • 利率以百分比形式展示（原始数据已乘以100）<br />
              • 利率反映了借贷成本，影响投资和消费决策<br />
              &nbsp;&nbsp;- 利率上升：借贷成本增加，可能抑制投资和消费<br />
              &nbsp;&nbsp;- 利率下降：借贷成本降低，可能刺激经济活动<br />
              • 点击右上角的"下载CSV"按钮可导出利率数据
            </Paragraph>
          </div>
        </Card>

        {/* 税收收入分析 */}
        <Title level={2} style={{ marginTop: 48 }}>📊 税收收入分析</Title>

        {/* 累计税收收入显示 */}
        <Row gutter={16} style={{ marginBottom: 24 }}>
          <Col span={12}>
            <Card>
              <Statistic
                title="累计税收收入（模拟期间）"
                value={data.environment.timeseries.reduce((sum, ts) => sum + ts.tax_revenue, 0).toFixed(2)}
                precision={2}
                valueStyle={{ color: '#13c2c2' }}
              />
              <Paragraph type="secondary" style={{ marginTop: 8 }}>
                从第1月到第{data.environment.timeseries.length}月的累计税收收入
              </Paragraph>
            </Card>
          </Col>
          <Col span={12}>
            <Card>
              <div style={{ padding: '8px 0' }}>
                <Title level={5} style={{ marginBottom: 16 }}>税收收入趋势解读</Title>
                <Paragraph style={{ fontSize: '14px', marginBottom: 0 }}>
                  {(() => {
                    const taxRevenues = data.environment.timeseries.map(ts => ts.tax_revenue);
                    const totalTax = taxRevenues.reduce((sum, val) => sum + val, 0);
                    const avgTax = totalTax / taxRevenues.length;
                    const maxTax = Math.max(...taxRevenues);
                    const minTax = Math.min(...taxRevenues);
                    const maxTaxMonth = taxRevenues.indexOf(maxTax);
                    const minTaxMonth = taxRevenues.indexOf(minTax);

                    // 计算趋势（前半段和后半段的平均值对比）
                    const midPoint = Math.floor(taxRevenues.length / 2);
                    const firstHalfAvg = taxRevenues.slice(0, midPoint).reduce((a, b) => a + b, 0) / midPoint;
                    const secondHalfAvg = taxRevenues.slice(midPoint).reduce((a, b) => a + b, 0) / (taxRevenues.length - midPoint);
                    const trendChange = ((secondHalfAvg - firstHalfAvg) / firstHalfAvg) * 100;

                    let trend = '';
                    if (trendChange > 10) {
                      trend = '税收收入整体呈上升趋势，财政收入状况改善';
                    } else if (trendChange < -10) {
                      trend = '税收收入整体呈下降趋势，财政收入面临压力';
                    } else {
                      trend = '税收收入整体保持稳定';
                    }

                    let volatility = '';
                    const taxRange = maxTax - minTax;
                    const volatilityPercent = (taxRange / avgTax) * 100;
                    if (volatilityPercent > 50) {
                      volatility = '波动幅度较大';
                    } else if (volatilityPercent > 25) {
                      volatility = '波动适中';
                    } else {
                      volatility = '波动较小';
                    }

                    return `在过去的${data.environment.timeseries.length}个月中，累计税收收入为${totalTax.toFixed(2)}，月均税收收入为${avgTax.toFixed(2)}。${trend}。当月税收收入最高点出现在第${maxTaxMonth + 1}月（${maxTax.toFixed(2)}），最低点出现在第${minTaxMonth + 1}月（${minTax.toFixed(2)}），${volatility}。后半期月均税收${secondHalfAvg.toFixed(2)}比前半期${firstHalfAvg.toFixed(2)}${trendChange >= 0 ? '增长' : '下降'}${Math.abs(trendChange).toFixed(1)}%。`;
                  })()}
                </Paragraph>
              </div>
            </Card>
          </Col>
        </Row>

        {/* 税收收入折线图 */}
        <Card>
          <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: 16 }}>
            <Title level={4} style={{ margin: 0 }}>税收收入趋势图</Title>
            <div style={{ display: 'flex', gap: 16 }}>
              <Radio.Group value={taxViewMode} onChange={(e) => setTaxViewMode(e.target.value)} buttonStyle="solid">
                <Radio.Button value="monthly">当月</Radio.Button>
                <Radio.Button value="cumulative">累计</Radio.Button>
              </Radio.Group>
              <Button
                type="primary"
                icon={<DownloadOutlined />}
                onClick={() => {
                  const taxRevenues = data.environment.timeseries.map(ts => ts.tax_revenue);
                  const cumulativeTax = [];
                  let sum = 0;
                  taxRevenues.forEach(tax => {
                    sum += tax;
                    cumulativeTax.push(sum);
                  });

                  const headers = taxViewMode === 'monthly'
                    ? ['月份', '当月税收收入']
                    : ['月份', '累计税收收入'];

                  const csvContent = [
                    headers.join(','),
                    ...data.environment.timeseries.map((ts, idx) => {
                      if (taxViewMode === 'monthly') {
                        return `第${idx + 1}月,${ts.tax_revenue.toFixed(2)}`;
                      } else {
                        return `第${idx + 1}月,${cumulativeTax[idx].toFixed(2)}`;
                      }
                    })
                  ].join('\n');

                  const blob = new Blob(['\ufeff' + csvContent], { type: 'text/csv;charset=utf-8;' });
                  const link = document.createElement('a');
                  const url = URL.createObjectURL(blob);
                  link.setAttribute('href', url);
                  link.setAttribute('download', `税收收入_${taxViewMode === 'monthly' ? '当月' : '累计'}_${new Date().toISOString().slice(0, 10)}.csv`);
                  link.style.visibility = 'hidden';
                  document.body.appendChild(link);
                  link.click();
                  document.body.removeChild(link);
                }}
              >
                下载CSV
              </Button>
            </div>
          </div>

          <ReactECharts
            option={{
              title: {
                text: taxViewMode === 'monthly' ? '当月税收收入走势' : '累计税收收入走势',
                left: 'center'
              },
              tooltip: {
                trigger: 'axis',
                formatter: (params) => {
                  const point = params[0];
                  return `第${point.name}月<br/>${taxViewMode === 'monthly' ? '当月' : '累计'}税收收入: ${point.value.toFixed(2)}`;
                }
              },
              xAxis: {
                type: 'category',
                data: data.environment.timeseries.map((ts, idx) => `第${idx + 1}月`),
                name: '月份',
                nameLocation: 'middle',
                nameGap: 30
              },
              yAxis: {
                type: 'value',
                name: taxViewMode === 'monthly' ? '当月税收收入' : '累计税收收入',
                nameLocation: 'middle',
                nameGap: 60,
                axisLabel: {
                  formatter: '{value}'
                }
              },
              series: [
                {
                  name: taxViewMode === 'monthly' ? '当月税收' : '累计税收',
                  type: 'line',
                  data: taxViewMode === 'monthly'
                    ? data.environment.timeseries.map(ts => ts.tax_revenue)
                    : (() => {
                        const cumulative = [];
                        let sum = 0;
                        data.environment.timeseries.forEach(ts => {
                          sum += ts.tax_revenue;
                          cumulative.push(sum);
                        });
                        return cumulative;
                      })(),
                  smooth: true,
                  itemStyle: { color: '#13c2c2' },
                  lineStyle: { width: 3 },
                  areaStyle: {
                    color: {
                      type: 'linear',
                      x: 0,
                      y: 0,
                      x2: 0,
                      y2: 1,
                      colorStops: [
                        { offset: 0, color: 'rgba(19, 194, 194, 0.3)' },
                        { offset: 1, color: 'rgba(19, 194, 194, 0.05)' }
                      ]
                    }
                  }
                }
              ],
              grid: { left: 80, right: 50, top: 80, bottom: 60 }
            }}
            style={{ height: 450 }}
          />

          <div style={{ padding: '16px 20px', background: '#fafafa', marginTop: 16, borderRadius: 4 }}>
            <Paragraph>
              <strong>说明：</strong><br />
              • <strong>当月</strong>：显示每月的税收收入<br />
              • <strong>累计</strong>：显示从第1月开始的累计税收收入<br />
              &nbsp;&nbsp;- 累计税收收入 = 所有月份税收收入之和<br />
              • 税收收入反映了政府的财政收入能力<br />
              &nbsp;&nbsp;- 税收收入上升：经济活动增强，税基扩大<br />
              &nbsp;&nbsp;- 税收收入下降：经济活动减弱，或税率调整<br />
              • 点击右上角的"下载CSV"按钮可导出当前视图的数据
            </Paragraph>
          </div>
        </Card>

        {/* 失业率分析 */}
        <Title level={2} style={{ marginTop: 48 }}>📊 失业率分析</Title>

        {/* 最新失业率显示 */}
        <Row gutter={16} style={{ marginBottom: 24 }}>
          <Col span={12}>
            <Card>
              <Statistic
                title="最新失业率（模拟期末）"
                value={monthly[monthly.length - 1].unemployment_rate.toFixed(2)}
                suffix="%"
                precision={2}
                valueStyle={{ color: '#fa8c16' }}
              />
              <Paragraph type="secondary" style={{ marginTop: 8 }}>
                第{monthly.length}月的失业率水平
              </Paragraph>
            </Card>
          </Col>
          <Col span={12}>
            <Card>
              <div style={{ padding: '8px 0' }}>
                <Title level={5} style={{ marginBottom: 16 }}>失业率趋势解读</Title>
                <Paragraph style={{ fontSize: '14px', marginBottom: 0 }}>
                  {(() => {
                    const unemploymentRates = monthly.map(m => m.unemployment_rate);
                    const firstRate = unemploymentRates[0];
                    const lastRate = unemploymentRates[unemploymentRates.length - 1];
                    const rateChange = lastRate - firstRate;
                    const maxRate = Math.max(...unemploymentRates);
                    const minRate = Math.min(...unemploymentRates);
                    const maxRateMonth = unemploymentRates.indexOf(maxRate);
                    const minRateMonth = unemploymentRates.indexOf(minRate);
                    const avgRate = unemploymentRates.reduce((a, b) => a + b, 0) / unemploymentRates.length;

                    // 计算趋势（前半段和后半段的平均值对比）
                    const midPoint = Math.floor(unemploymentRates.length / 2);
                    const firstHalfAvg = unemploymentRates.slice(0, midPoint).reduce((a, b) => a + b, 0) / midPoint;
                    const secondHalfAvg = unemploymentRates.slice(midPoint).reduce((a, b) => a + b, 0) / (unemploymentRates.length - midPoint);
                    const trendChange = secondHalfAvg - firstHalfAvg;

                    let trend = '';
                    if (trendChange > 2) {
                      trend = '失业率整体呈上升趋势，就业市场面临压力';
                    } else if (trendChange < -2) {
                      trend = '失业率整体呈下降趋势，就业市场状况改善';
                    } else {
                      trend = '失业率整体保持稳定';
                    }

                    let assessment = '';
                    if (avgRate < 5) {
                      assessment = '平均失业率较低，就业市场健康';
                    } else if (avgRate < 10) {
                      assessment = '平均失业率处于中等水平';
                    } else {
                      assessment = '平均失业率较高，就业压力较大';
                    }

                    let volatility = '';
                    const rateRange = maxRate - minRate;
                    if (rateRange > 10) {
                      volatility = '波动幅度较大，就业市场不稳定';
                    } else if (rateRange > 5) {
                      volatility = '波动适中';
                    } else {
                      volatility = '波动较小，就业市场相对稳定';
                    }

                    return `在过去的${monthly.length}个月中，失业率从${firstRate.toFixed(2)}%${rateChange >= 0 ? '上升' : '下降'}至${lastRate.toFixed(2)}%，累计变化${Math.abs(rateChange).toFixed(2)}个百分点。${trend}。失业率最高点出现在第${maxRateMonth + 1}月（${maxRate.toFixed(2)}%），最低点出现在第${minRateMonth + 1}月（${minRate.toFixed(2)}%），${volatility}。平均失业率为${avgRate.toFixed(2)}%，${assessment}。`;
                  })()}
                </Paragraph>
              </div>
            </Card>
          </Col>
        </Row>

        {/* 失业率折线图 */}
        <Card>
          <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: 16 }}>
            <Title level={4} style={{ margin: 0 }}>失业率趋势图</Title>
            <Button
              type="primary"
              icon={<DownloadOutlined />}
              onClick={() => {
                const headers = ['月份', '失业率(%)'];
                const csvContent = [
                  headers.join(','),
                  ...monthly.map((m, idx) =>
                    `第${idx + 1}月,${m.unemployment_rate.toFixed(2)}`
                  )
                ].join('\n');

                const blob = new Blob(['\ufeff' + csvContent], { type: 'text/csv;charset=utf-8;' });
                const link = document.createElement('a');
                const url = URL.createObjectURL(blob);
                link.setAttribute('href', url);
                link.setAttribute('download', `失业率_${new Date().toISOString().slice(0, 10)}.csv`);
                link.style.visibility = 'hidden';
                document.body.appendChild(link);
                link.click();
                document.body.removeChild(link);
              }}
            >
              下载CSV
            </Button>
          </div>

          <ReactECharts
            option={{
              title: {
                text: '失业率走势',
                left: 'center'
              },
              tooltip: {
                trigger: 'axis',
                formatter: (params) => {
                  const point = params[0];
                  return `第${point.name}月<br/>失业率: ${point.value.toFixed(2)}%`;
                }
              },
              xAxis: {
                type: 'category',
                data: monthly.map((m, idx) => `第${idx + 1}月`),
                name: '月份',
                nameLocation: 'middle',
                nameGap: 30
              },
              yAxis: {
                type: 'value',
                name: '失业率(%)',
                nameLocation: 'middle',
                nameGap: 50,
                axisLabel: {
                  formatter: '{value}%'
                }
              },
              series: [
                {
                  name: '失业率',
                  type: 'line',
                  data: monthly.map(m => m.unemployment_rate),
                  smooth: true,
                  itemStyle: { color: '#fa8c16' },
                  lineStyle: { width: 3 },
                  areaStyle: {
                    color: {
                      type: 'linear',
                      x: 0,
                      y: 0,
                      x2: 0,
                      y2: 1,
                      colorStops: [
                        { offset: 0, color: 'rgba(250, 140, 22, 0.3)' },
                        { offset: 1, color: 'rgba(250, 140, 22, 0.05)' }
                      ]
                    }
                  }
                }
              ],
              grid: { left: 80, right: 50, top: 80, bottom: 60 }
            }}
            style={{ height: 450 }}
          />

          <div style={{ padding: '16px 20px', background: '#fafafa', marginTop: 16, borderRadius: 4 }}>
            <Paragraph>
              <strong>说明：</strong><br />
              • 失业率数据来源于指标计算模块中的 unemployment_rate 字段<br />
              • 失业率 = (失业人数 / 总劳动力人口) × 100%<br />
              • 失业率是衡量就业市场健康状况的重要指标<br />
              &nbsp;&nbsp;- 失业率上升：就业市场疲软，经济活动减弱<br />
              &nbsp;&nbsp;- 失业率下降：就业市场改善，经济活动增强<br />
              &nbsp;&nbsp;- 自然失业率通常在4-6%之间<br />
              • 点击右上角的"下载CSV"按钮可导出失业率数据
            </Paragraph>
          </div>
        </Card>

        {/* 基尼系数分析 */}
        <Title level={2} style={{ marginTop: 48 }}>📊 基尼系数分析</Title>

        {/* 最新基尼系数显示 */}
        <Row gutter={16} style={{ marginBottom: 24 }}>
          <Col span={12}>
            <Card>
              <Statistic
                title="最新基尼系数（模拟期末）"
                value={monthly[monthly.length - 1].gini_coefficient.toFixed(4)}
                precision={4}
                valueStyle={{ color: '#eb2f96' }}
              />
              <Paragraph type="secondary" style={{ marginTop: 8 }}>
                第{monthly.length}月的基尼系数水平（0表示完全平等，1表示完全不平等）
              </Paragraph>
            </Card>
          </Col>
          <Col span={12}>
            <Card>
              <div style={{ padding: '8px 0' }}>
                <Title level={5} style={{ marginBottom: 16 }}>基尼系数趋势解读</Title>
                <Paragraph style={{ fontSize: '14px', marginBottom: 0 }}>
                  {(() => {
                    const giniValues = monthly.map(m => m.gini_coefficient);
                    const firstGini = giniValues[0];
                    const lastGini = giniValues[giniValues.length - 1];
                    const giniChange = lastGini - firstGini;
                    const maxGini = Math.max(...giniValues);
                    const minGini = Math.min(...giniValues);
                    const maxGiniMonth = giniValues.indexOf(maxGini);
                    const minGiniMonth = giniValues.indexOf(minGini);
                    const avgGini = giniValues.reduce((a, b) => a + b, 0) / giniValues.length;

                    // 计算趋势（前半段和后半段的平均值对比）
                    const midPoint = Math.floor(giniValues.length / 2);
                    const firstHalfAvg = giniValues.slice(0, midPoint).reduce((a, b) => a + b, 0) / midPoint;
                    const secondHalfAvg = giniValues.slice(midPoint).reduce((a, b) => a + b, 0) / (giniValues.length - midPoint);
                    const trendChange = secondHalfAvg - firstHalfAvg;

                    let trend = '';
                    if (trendChange > 0.05) {
                      trend = '基尼系数整体呈上升趋势，财富不平等程度加剧';
                    } else if (trendChange < -0.05) {
                      trend = '基尼系数整体呈下降趋势，财富分配更加平等';
                    } else {
                      trend = '基尼系数整体保持稳定';
                    }

                    let assessment = '';
                    if (avgGini < 0.3) {
                      assessment = '平均基尼系数较低，财富分配相对平等';
                    } else if (avgGini < 0.4) {
                      assessment = '平均基尼系数处于合理区间，财富分配基本均衡';
                    } else if (avgGini < 0.5) {
                      assessment = '平均基尼系数偏高，存在一定程度的财富不平等';
                    } else {
                      assessment = '平均基尼系数很高，财富分配严重不平等';
                    }

                    let volatility = '';
                    const giniRange = maxGini - minGini;
                    if (giniRange > 0.15) {
                      volatility = '波动幅度较大，财富分配状况不稳定';
                    } else if (giniRange > 0.08) {
                      volatility = '波动适中';
                    } else {
                      volatility = '波动较小，财富分配状况相对稳定';
                    }

                    return `在过去的${monthly.length}个月中，基尼系数从${firstGini.toFixed(4)}${giniChange >= 0 ? '上升' : '下降'}至${lastGini.toFixed(4)}，累计变化${Math.abs(giniChange).toFixed(4)}。${trend}。基尼系数最高点出现在第${maxGiniMonth + 1}月（${maxGini.toFixed(4)}），最低点出现在第${minGiniMonth + 1}月（${minGini.toFixed(4)}），${volatility}。平均基尼系数为${avgGini.toFixed(4)}，${assessment}。`;
                  })()}
                </Paragraph>
              </div>
            </Card>
          </Col>
        </Row>

        {/* 基尼系数折线图 */}
        <Card>
          <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: 16 }}>
            <Title level={4} style={{ margin: 0 }}>基尼系数趋势图</Title>
            <Button
              type="primary"
              icon={<DownloadOutlined />}
              onClick={() => {
                const headers = ['月份', '基尼系数'];
                const csvContent = [
                  headers.join(','),
                  ...monthly.map((m, idx) =>
                    `第${idx + 1}月,${m.gini_coefficient.toFixed(4)}`
                  )
                ].join('\n');

                const blob = new Blob(['\ufeff' + csvContent], { type: 'text/csv;charset=utf-8;' });
                const link = document.createElement('a');
                const url = URL.createObjectURL(blob);
                link.setAttribute('href', url);
                link.setAttribute('download', `基尼系数_${new Date().toISOString().slice(0, 10)}.csv`);
                link.style.visibility = 'hidden';
                document.body.appendChild(link);
                link.click();
                document.body.removeChild(link);
              }}
            >
              下载CSV
            </Button>
          </div>

          <ReactECharts
            option={{
              title: {
                text: '基尼系数走势',
                left: 'center'
              },
              tooltip: {
                trigger: 'axis',
                formatter: (params) => {
                  const point = params[0];
                  return `第${point.name}月<br/>基尼系数: ${point.value.toFixed(4)}`;
                }
              },
              xAxis: {
                type: 'category',
                data: monthly.map((m, idx) => `第${idx + 1}月`),
                name: '月份',
                nameLocation: 'middle',
                nameGap: 30
              },
              yAxis: {
                type: 'value',
                name: '基尼系数',
                nameLocation: 'middle',
                nameGap: 50,
                min: 0,
                max: 1,
                axisLabel: {
                  formatter: '{value}'
                }
              },
              series: [
                {
                  name: '基尼系数',
                  type: 'line',
                  data: monthly.map(m => m.gini_coefficient),
                  smooth: true,
                  itemStyle: { color: '#eb2f96' },
                  lineStyle: { width: 3 },
                  areaStyle: {
                    color: {
                      type: 'linear',
                      x: 0,
                      y: 0,
                      x2: 0,
                      y2: 1,
                      colorStops: [
                        { offset: 0, color: 'rgba(235, 47, 150, 0.3)' },
                        { offset: 1, color: 'rgba(235, 47, 150, 0.05)' }
                      ]
                    }
                  },
                  markLine: {
                    silent: true,
                    lineStyle: { color: '#faad14', type: 'dashed' },
                    data: [
                      { yAxis: 0.3, label: { formatter: '合理区间下限 (0.3)' } },
                      { yAxis: 0.4, label: { formatter: '合理区间上限 (0.4)' } }
                    ]
                  }
                }
              ],
              grid: { left: 80, right: 50, top: 80, bottom: 60 }
            }}
            style={{ height: 450 }}
          />

          <div style={{ padding: '16px 20px', background: '#fafafa', marginTop: 16, borderRadius: 4 }}>
            <Paragraph>
              <strong>说明：</strong><br />
              • 基尼系数用于衡量财富分配的不平等程度<br />
              • 基尼系数范围：0（完全平等）到 1（完全不平等）<br />
              • 合理区间：通常认为0.3-0.4之间是相对合理的<br />
              &nbsp;&nbsp;- 基尼系数 &lt; 0.3：财富分配较为平等<br />
              &nbsp;&nbsp;- 基尼系数 0.3-0.4：财富分配基本合理<br />
              &nbsp;&nbsp;- 基尼系数 0.4-0.5：存在明显的财富不平等<br />
              &nbsp;&nbsp;- 基尼系数 &gt; 0.5：财富分配严重不平等<br />
              • 图中黄色虚线标识了合理区间的上下限<br />
              • 点击右上角的"下载CSV"按钮可导出基尼系数数据
            </Paragraph>
          </div>
        </Card>
      </div>
    );
  };

  // 校验模块视图 - 包含所有图表
  const ValidationView = () => {
    const { metrics } = data;
    const monthly = metrics.monthly;

    // 组合图表1: 失业率和通胀率
    const unemploymentInflationOption = {
      title: { text: '失业率与通胀率月度趋势', left: 'center' },
      tooltip: { trigger: 'axis' },
      legend: { data: ['失业率', '通胀率'], top: 30 },
      xAxis: { type: 'category', data: monthly.map((m, idx) => `第${idx + 1}月`) },
      yAxis: [
        {
          type: 'value',
          name: '失业率(%)',
          position: 'left',
          axisLabel: { formatter: '{value}%' }
        },
        {
          type: 'value',
          name: '通胀率(%)',
          position: 'right',
          axisLabel: { formatter: '{value}%' }
        }
      ],
      series: [
        {
          name: '失业率',
          data: monthly.map(m => m.unemployment_rate),
          type: 'line',
          smooth: true,
          itemStyle: { color: '#1890ff' },
          yAxisIndex: 0
        },
        {
          name: '通胀率',
          data: monthly.map(m => m.inflation_rate),
          type: 'line',
          smooth: true,
          itemStyle: { color: '#ff7875' },
          yAxisIndex: 1
        }
      ],
      grid: { left: 70, right: 70, top: 80, bottom: 50 }
    };

    // 组合图表2: 失业率和GDP增长率
    const unemploymentGdpOption = {
      title: { text: '失业率与GDP增长率月度趋势', left: 'center' },
      tooltip: { trigger: 'axis' },
      legend: { data: ['失业率', 'GDP增长率'], top: 30 },
      xAxis: { type: 'category', data: monthly.map((m, idx) => `第${idx + 1}月`) },
      yAxis: [
        {
          type: 'value',
          name: '失业率(%)',
          position: 'left',
          axisLabel: { formatter: '{value}%' }
        },
        {
          type: 'value',
          name: 'GDP增长率(%)',
          position: 'right',
          axisLabel: { formatter: '{value}%' }
        }
      ],
      series: [
        {
          name: '失业率',
          data: monthly.map(m => m.unemployment_rate),
          type: 'line',
          smooth: true,
          itemStyle: { color: '#1890ff' },
          yAxisIndex: 0
        },
        {
          name: 'GDP增长率',
          data: monthly.map(m => m.gdp_growth_rate),
          type: 'line',
          smooth: true,
          itemStyle: { color: '#52c41a' },
          yAxisIndex: 1
        }
      ],
      grid: { left: 70, right: 70, top: 80, bottom: 50 }
    };

    // 散点图1: 失业率 vs 通胀率
    const unemploymentInflationScatterOption = {
      title: { text: '失业率与通胀率关系散点图 (菲利普斯曲线)', left: 'center' },
      tooltip: {
        trigger: 'item',
        formatter: (params) => `失业率: ${params.value[0].toFixed(2)}%<br/>通胀率: ${params.value[1].toFixed(2)}%`
      },
      xAxis: {
        name: '失业率(%)',
        nameLocation: 'middle',
        nameGap: 30,
        type: 'value'
      },
      yAxis: {
        name: '通胀率(%)',
        nameLocation: 'middle',
        nameGap: 40,
        type: 'value'
      },
      series: [
        {
          type: 'scatter',
          data: monthly.map(m => [m.unemployment_rate, m.inflation_rate]),
          symbolSize: 15,
          itemStyle: {
            color: '#1890ff',
            opacity: 0.7
          },
          markLine: phillipsData ? {
            silent: true,
            lineStyle: { color: 'red', type: 'dashed', width: 2 },
            data: [
              [
                {
                  coord: [
                    Math.min(...monthly.map(m => m.unemployment_rate)),
                    phillipsData.regression.slope * Math.min(...monthly.map(m => m.unemployment_rate)) + phillipsData.regression.intercept
                  ]
                },
                {
                  coord: [
                    Math.max(...monthly.map(m => m.unemployment_rate)),
                    phillipsData.regression.slope * Math.max(...monthly.map(m => m.unemployment_rate)) + phillipsData.regression.intercept
                  ]
                }
              ]
            ],
            label: { show: false }
          } : undefined
        }
      ],
      grid: { left: 70, right: 50, top: 60, bottom: 60 }
    };

    // 散点图2: 失业率 vs GDP增长率
    const unemploymentGdpScatterOption = {
      title: { text: '失业率与GDP增长率关系散点图 (奥肯定律)', left: 'center' },
      tooltip: {
        trigger: 'item',
        formatter: (params) => `失业率: ${params.value[0].toFixed(2)}%<br/>GDP增长率: ${params.value[1].toFixed(2)}%`
      },
      xAxis: {
        name: '失业率(%)',
        nameLocation: 'middle',
        nameGap: 30,
        type: 'value'
      },
      yAxis: {
        name: 'GDP增长率(%)',
        nameLocation: 'middle',
        nameGap: 40,
        type: 'value'
      },
      series: [
        {
          type: 'scatter',
          data: monthly.map(m => [m.unemployment_rate, m.gdp_growth_rate]),
          symbolSize: 15,
          itemStyle: {
            color: '#52c41a',
            opacity: 0.7
          },
          markLine: okunData ? {
            silent: true,
            lineStyle: { color: 'red', type: 'dashed', width: 2 },
            data: [
              [
                {
                  coord: [
                    Math.min(...monthly.map(m => m.unemployment_rate)),
                    okunData.regression.slope * Math.min(...monthly.map(m => m.unemployment_rate)) + okunData.regression.intercept
                  ]
                },
                {
                  coord: [
                    Math.max(...monthly.map(m => m.unemployment_rate)),
                    okunData.regression.slope * Math.max(...monthly.map(m => m.unemployment_rate)) + okunData.regression.intercept
                  ]
                }
              ]
            ],
            label: { show: false }
          } : undefined
        }
      ],
      grid: { left: 70, right: 50, top: 60, bottom: 60 }
    };

    // 创建详细散点图选项（用于Tab）
    const createScatterOption = (relationData, title, xName, yName) => {
      const scatterData = relationData.data_points.map(p => [p.x, p.y]);
      const regression = relationData.regression;

      const xMin = Math.min(...scatterData.map(p => p[0]));
      const xMax = Math.max(...scatterData.map(p => p[0]));
      const regressionLine = [
        [xMin, regression.slope * xMin + regression.intercept],
        [xMax, regression.slope * xMax + regression.intercept]
      ];

      return {
        title: { text: title, left: 'center' },
        xAxis: { name: xName, nameLocation: 'middle', nameGap: 30 },
        yAxis: { name: yName, nameLocation: 'middle', nameGap: 40 },
        series: [
          {
            name: '数据点',
            type: 'scatter',
            data: scatterData,
            symbolSize: 12,
            itemStyle: { color: '#1890ff' }
          },
          {
            name: '回归趋势线',
            type: 'line',
            data: regressionLine,
            lineStyle: { color: 'red', type: 'dashed', width: 2 },
            showSymbol: false
          }
        ],
        legend: { data: ['数据点', '回归趋势线'], top: 30 },
        tooltip: { trigger: 'item' },
        grid: { left: 70, right: 50, top: 80, bottom: 60 }
      };
    };

    return (
      <div>
        <Title level={2}>✅ 校验模块 - 经济关系分析</Title>

        {/* 月度趋势组合图 */}
        <Title level={3} style={{ marginTop: 24 }}>📈 月度趋势组合图</Title>
        <Row gutter={16} style={{ marginBottom: 24 }}>
          <Col span={12}>
            <Card>
              <ReactECharts option={unemploymentInflationOption} style={{ height: 400 }} />
            </Card>
          </Col>
          <Col span={12}>
            <Card>
              <ReactECharts option={unemploymentGdpOption} style={{ height: 400 }} />
            </Card>
          </Col>
        </Row>

        {/* 散点图分析 */}
        <Title level={3} style={{ marginTop: 24 }}>📊 经济关系散点图分析</Title>
        <Row gutter={16} style={{ marginBottom: 24 }}>
          <Col span={12}>
            <Card>
              <ReactECharts option={unemploymentInflationScatterOption} style={{ height: 400 }} />
              <div style={{ padding: '16px 20px', background: '#fafafa', marginTop: 16, borderRadius: 4 }}>
                <Title level={5}>💡 菲利普斯曲线分析</Title>
                <Paragraph style={{ marginBottom: 8 }}>
                  {phillipsData && (
                    <>
                      <strong>回归方程:</strong> {phillipsData.regression.equation}<br />
                      <strong>相关系数:</strong> {phillipsData.regression.correlation.toFixed(4)}
                      (R² = {phillipsData.regression.r_squared.toFixed(4)})<br />
                      <strong>经济学解释:</strong> 菲利普斯曲线反映失业率与通胀率的短期权衡关系。
                      {Math.abs(phillipsData.regression.correlation) > 0.5
                        ? phillipsData.regression.correlation < 0
                          ? '本次模拟显示较强负相关,失业率下降时通胀率上升,符合经典理论。'
                          : '本次模拟显示正相关,可能出现"滞胀"现象,需警惕。'
                        : '本次模拟相关性较弱,可能受其他宏观因素影响。'
                      }
                    </>
                  )}
                </Paragraph>
              </div>
            </Card>
          </Col>
          <Col span={12}>
            <Card>
              <ReactECharts option={unemploymentGdpScatterOption} style={{ height: 400 }} />
              <div style={{ padding: '16px 20px', background: '#fafafa', marginTop: 16, borderRadius: 4 }}>
                <Title level={5}>💡 奥肯定律分析</Title>
                <Paragraph style={{ marginBottom: 8 }}>
                  {okunData && (
                    <>
                      <strong>回归方程:</strong> {okunData.regression.equation}<br />
                      <strong>相关系数:</strong> {okunData.regression.correlation.toFixed(4)}
                      (R² = {okunData.regression.r_squared.toFixed(4)})<br />
                      <strong>奥肯系数:</strong> {Math.abs(okunData.regression.slope).toFixed(4)}<br />
                      <strong>经济学解释:</strong> 奥肯定律描述失业率与GDP增长的负相关关系。
                      {Math.abs(okunData.regression.correlation) > 0.5
                        ? okunData.regression.correlation < 0
                          ? `本次模拟显示较强负相关,GDP增长1%对应失业率下降约${(1 / Math.abs(okunData.regression.slope)).toFixed(2)}%,符合奥肯定律。`
                          : '本次模拟显示正相关,这是异常情况,可能是"无就业增长"。'
                        : '本次模拟相关性较弱,经济增长可能主要由资本或技术驱动。'
                      }
                    </>
                  )}
                </Paragraph>
              </div>
            </Card>
          </Col>
        </Row>

        {/* 经济关系详细分析 - Tab形式 */}
        <Title level={3} style={{ marginTop: 24 }}>📈 经济关系详细分析</Title>
        <Tabs defaultActiveKey="1">
          <Tabs.TabPane tab="菲利普斯曲线" key="1">
            <Card>
              <ReactECharts
                option={createScatterOption(
                  phillipsData,
                  '菲利普斯曲线: 失业率与通胀率关系',
                  '失业率(%)',
                  '通胀率(%)'
                )}
                style={{ height: 500 }}
              />
              <div style={{ marginTop: 24, padding: '0 20px' }}>
                <Title level={4}>📊 回归分析</Title>
                <Paragraph>
                  <strong>回归方程:</strong> {phillipsData.regression.equation}<br />
                  <strong>R²值:</strong> {phillipsData.regression.r_squared.toFixed(4)}<br />
                  <strong>相关系数:</strong> {phillipsData.regression.correlation.toFixed(4)}
                </Paragraph>

                <Title level={4}>💡 经济学解释</Title>
                <Paragraph>
                  <strong>菲利普斯曲线</strong>反映了失业率与通胀率之间的短期权衡关系:
                  <ul>
                    <li>当失业率<strong>下降</strong>时,劳动力市场趋紧,工资和价格上涨压力增大,导致通胀率<strong>上升</strong></li>
                    <li>当失业率<strong>上升</strong>时,需求减少,价格上涨压力下降,通胀率<strong>降低</strong></li>
                  </ul>
                </Paragraph>

                <Title level={4}>🎯 本次模拟结论</Title>
                <Paragraph>
                  相关系数为 <strong>{phillipsData.regression.correlation.toFixed(4)}</strong>,
                  {Math.abs(phillipsData.regression.correlation) > 0.5
                    ? phillipsData.regression.correlation < 0
                      ? ' 显示出较强的<strong>负相关</strong>关系,符合经典菲利普斯曲线理论。'
                      : ' 显示出<strong>正相关</strong>关系,可能出现"滞胀"现象。'
                    : ' 相关性较弱,失业率与通胀率关系不明显,可能受其他因素影响。'
                  }
                </Paragraph>
              </div>
            </Card>
          </Tabs.TabPane>

          <Tabs.TabPane tab="奥肯定律" key="2">
            <Card>
              <ReactECharts
                option={createScatterOption(
                  okunData,
                  '奥肯定律: 失业率与GDP增长率关系',
                  '失业率(%)',
                  'GDP增长率(%)'
                )}
                style={{ height: 500 }}
              />
              <div style={{ marginTop: 24, padding: '0 20px' }}>
                <Title level={4}>📊 回归分析</Title>
                <Paragraph>
                  <strong>回归方程:</strong> {okunData.regression.equation}<br />
                  <strong>R²值:</strong> {okunData.regression.r_squared.toFixed(4)}<br />
                  <strong>相关系数:</strong> {okunData.regression.correlation.toFixed(4)}<br />
                  <strong>奥肯系数:</strong> {Math.abs(okunData.regression.slope).toFixed(4)}
                </Paragraph>

                <Title level={4}>💡 经济学解释</Title>
                <Paragraph>
                  <strong>奥肯定律</strong>描述了失业率与GDP增长之间的负相关关系:
                  <ul>
                    <li>当GDP<strong>快速增长</strong>时,企业增加雇佣,失业率<strong>下降</strong></li>
                    <li>当GDP增长<strong>缓慢或负增长</strong>时,企业裁员,失业率<strong>上升</strong></li>
                  </ul>
                </Paragraph>

                <Title level={4}>🎯 本次模拟结论</Title>
                <Paragraph>
                  相关系数为 <strong>{okunData.regression.correlation.toFixed(4)}</strong>,
                  奥肯系数为 <strong>{Math.abs(okunData.regression.slope).toFixed(4)}</strong>。
                  {Math.abs(okunData.regression.correlation) > 0.5
                    ? okunData.regression.correlation < 0
                      ? ' 显示出较强的<strong>负相关</strong>关系,符合奥肯定律。失业率下降1%对应GDP增长约' + Math.abs(okunData.regression.slope).toFixed(2) + '%。'
                      : ' 显示出正相关关系,这是异常情况,可能是"无就业增长"现象。'
                    : ' 相关性较弱,经济增长可能主要由资本或技术驱动,就业弹性较低。'
                  }
                </Paragraph>
              </div>
            </Card>
          </Tabs.TabPane>
        </Tabs>
      </div>
    );
  };

  // 智能体详情视图
  const AgentsView = () => {
    const { agents, metadata } = data;

    // 表格列定义
    const columns = [
      {
        title: 'ID',
        dataIndex: 'displayId',
        key: 'id',
        width: 60,
        sorter: (a, b) => a.displayId - b.displayId,
      },
      {
        title: '姓名',
        dataIndex: 'name',
        key: 'name',
        width: 100,
      },
      {
        title: '年龄',
        dataIndex: 'age',
        key: 'age',
        width: 80,
        sorter: (a, b) => a.age - b.age,
      },
      {
        title: '城市',
        dataIndex: 'city',
        key: 'city',
        width: 100,
      },
      {
        title: '职业',
        dataIndex: 'job',
        key: 'job',
        width: 100,
      },
      {
        title: '技能水平',
        dataIndex: 'skill',
        key: 'skill',
        width: 100,
        sorter: (a, b) => a.skill - b.skill,
        render: (skill) => <Tag color="blue">{skill.toFixed(2)}</Tag>,
      },
      {
        title: '最终财富（元）',
        dataIndex: 'final_wealth',
        key: 'final_wealth',
        width: 130,
        sorter: (a, b) => a.final_wealth - b.final_wealth,
        render: (wealth) => (
          <span style={{ color: wealth > 500 ? '#52c41a' : '#ff7875' }}>
            ¥{wealth.toFixed(2)}
          </span>
        ),
      },
      {
        title: '平均收入（元）',
        dataIndex: 'avg_income',
        key: 'avg_income',
        width: 130,
        sorter: (a, b) => a.avg_income - b.avg_income,
        render: (income) => `¥${income.toFixed(2)}`,
      },
      {
        title: '就业率',
        dataIndex: 'employment_rate',
        key: 'employment_rate',
        width: 100,
        sorter: (a, b) => a.employment_rate - b.employment_rate,
        render: (rate) => (
          <Tag color={rate > 70 ? 'green' : rate > 40 ? 'orange' : 'red'}>
            {rate.toFixed(1)}%
          </Tag>
        ),
      },
    ];

    // 准备表格数据
    const tableData = agents.map(agent => {
      const timeseries = agent.timeseries || [];
      const finalWealth = timeseries.length > 0 ? timeseries[timeseries.length - 1].wealth : 0;

      // 计算平均收入
      const totalIncome = timeseries.reduce((sum, t) => sum + (t.income || 0), 0);
      const avgIncome = timeseries.length > 0 ? totalIncome / timeseries.length : 0;

      // 计算就业率
      const employedMonths = timeseries.filter(t => t.employed).length;
      const employmentRate = timeseries.length > 0 ? (employedMonths / timeseries.length) * 100 : 0;

      return {
        key: agent.id,
        id: agent.id,
        displayId: parseInt(agent.id) + 1,  // 显示ID从1开始
        name: agent.name,
        age: agent.age,
        city: agent.city,
        job: agent.job,
        skill: agent.skill,
        final_wealth: finalWealth,
        avg_income: avgIncome,
        employment_rate: employmentRate,
      };
    });

    // 展开行 - 显示Agent的时间序列数据
    const expandedRowRender = (record) => {
      const agent = agents.find(a => a.id === record.id);
      if (!agent || !agent.timeseries) return null;

      const timeseries = agent.timeseries;

      // 财富趋势图
      const wealthChartOption = {
        title: { text: `${agent.name} (ID: ${parseInt(agent.id) + 1}) - 财富变化`, left: 'center', textStyle: { fontSize: 14 } },
        tooltip: { trigger: 'axis', formatter: (params) => `${params[0].name}<br/>财富: ¥${params[0].value.toFixed(2)}` },
        xAxis: {
          type: 'category',
          data: timeseries.map((t, idx) => `第${idx + 1}月`)
        },
        yAxis: { type: 'value', name: '财富（元）', axisLabel: { formatter: '¥{value}' } },
        series: [{
          data: timeseries.map(t => t.wealth),
          type: 'line',
          smooth: true,
          itemStyle: { color: '#1890ff' }
        }]
      };

      // 收入趋势图
      const incomeChartOption = {
        title: { text: '收入变化', left: 'center', textStyle: { fontSize: 14 } },
        tooltip: { trigger: 'axis', formatter: (params) => `${params[0].name}<br/>收入: ¥${params[0].value.toFixed(2)}` },
        xAxis: {
          type: 'category',
          data: timeseries.map((t, idx) => `第${idx + 1}月`)
        },
        yAxis: { type: 'value', name: '收入（元）', axisLabel: { formatter: '¥{value}' } },
        series: [{
          data: timeseries.map(t => t.income || 0),
          type: 'bar',
          itemStyle: { color: '#52c41a' }
        }]
      };

      return (
        <div style={{ padding: '16px', background: '#fafafa' }}>
          <Row gutter={16}>
            <Col span={12}>
              <Card size="small">
                <ReactECharts option={wealthChartOption} style={{ height: 250 }} />
              </Card>
            </Col>
            <Col span={12}>
              <Card size="small">
                <ReactECharts option={incomeChartOption} style={{ height: 250 }} />
              </Card>
            </Col>
          </Row>
          <Card size="small" style={{ marginTop: 16 }}>
            <Title level={5}>基本信息</Title>
            <Row gutter={[16, 8]}>
              <Col span={6}><strong>姓名:</strong> {agent.name}</Col>
              <Col span={6}><strong>年龄:</strong> {agent.age}岁</Col>
              <Col span={6}><strong>城市:</strong> {agent.city}</Col>
              <Col span={6}><strong>职业:</strong> {agent.job}</Col>
              <Col span={6}><strong>技能水平:</strong> {agent.skill.toFixed(2)}</Col>
              <Col span={6}><strong>初始财富:</strong> ¥{timeseries[0]?.wealth.toFixed(2) || 0}</Col>
              <Col span={6}><strong>最终财富:</strong> ¥{record.final_wealth.toFixed(2)}</Col>
              <Col span={6}><strong>财富变化:</strong>
                <span style={{ color: record.final_wealth - timeseries[0]?.wealth >= 0 ? '#52c41a' : '#ff7875' }}>
                  {record.final_wealth - (timeseries[0]?.wealth || 0) >= 0 ? '+' : ''}¥{(record.final_wealth - (timeseries[0]?.wealth || 0)).toFixed(2)}
                </span>
              </Col>
            </Row>
          </Card>
        </div>
      );
    };

    return (
      <div>
        <Title level={2}>👥 智能体详情</Title>
        <Paragraph>
          本次模拟共有 <strong>{metadata.num_agents}</strong> 个智能体，运行了 <strong>{metadata.num_timesteps}</strong> 个时间步。
          点击每行可展开查看该智能体的详细信息和行为轨迹。
        </Paragraph>

        {/* 统计卡片 */}
        <Row gutter={16} style={{ marginBottom: 24 }}>
          <Col span={6}>
            <Card>
              <Statistic
                title="智能体总数"
                value={metadata.num_agents}
                prefix={<TeamOutlined />}
              />
            </Card>
          </Col>
          <Col span={6}>
            <Card>
              <Statistic
                title="平均最终财富（元）"
                value={(tableData.reduce((sum, a) => sum + a.final_wealth, 0) / tableData.length).toFixed(2)}
                prefix="¥"
                valueStyle={{ color: '#3f8600' }}
              />
            </Card>
          </Col>
          <Col span={6}>
            <Card>
              <Statistic
                title="平均就业率"
                value={(tableData.reduce((sum, a) => sum + a.employment_rate, 0) / tableData.length).toFixed(1)}
                suffix="%"
                valueStyle={{ color: '#1890ff' }}
              />
            </Card>
          </Col>
          <Col span={6}>
            <Card>
              <Statistic
                title="平均收入（元）"
                value={(tableData.reduce((sum, a) => sum + a.avg_income, 0) / tableData.length).toFixed(2)}
                prefix="¥"
                valueStyle={{ color: '#cf1322' }}
              />
            </Card>
          </Col>
        </Row>

        {/* 智能体列表 */}
        <Card>
          <Table
            columns={columns}
            dataSource={tableData}
            expandable={{
              expandedRowRender,
              rowExpandable: (record) => true,
            }}
            pagination={{
              pageSize: 10,
              showTotal: (total) => `共 ${total} 个智能体`,
            }}
            scroll={{ x: 1000 }}
          />
        </Card>
      </div>
    );
  };

  return (
    <Layout style={{ minHeight: '100vh' }}>
      <Header style={{ color: 'white', fontSize: '24px', fontWeight: 'bold' }}>
        🏦 EconAgent 经济模拟数据仪表板
      </Header>
      <Layout>
        <Sider width={200} style={{ background: '#fff' }}>
          <Menu
            mode="inline"
            selectedKeys={[currentView]}
            onClick={({ key }) => setCurrentView(key)}
            style={{ height: '100%', borderRight: 0 }}
          >
            <Menu.Item key="overview" icon={<DashboardOutlined />}>
              概览模块
            </Menu.Item>
            <Menu.Item key="validation" icon={<CheckCircleOutlined />}>
              校验模块
            </Menu.Item>
            <Menu.Item key="agents" icon={<TeamOutlined />}>
              智能体详情
            </Menu.Item>
            <Menu.Item key="whitebox" icon={<EyeOutlined />}>
              白盒可视化
            </Menu.Item>
            <Menu.Item key="decision-trace" icon={<BulbOutlined />}>
              决策推理轨迹
            </Menu.Item>
            <Menu.Item key="agent-comparison" icon={<SwapOutlined />}>
              Agent 对比分析
            </Menu.Item>
          </Menu>
        </Sider>
        <Content style={{ padding: '24px', background: '#f0f2f5', minHeight: 280 }}>
          {currentView === 'overview' && <OverviewView />}
          {currentView === 'validation' && <ValidationView />}
          {currentView === 'agents' && <AgentsView />}
          {currentView === 'whitebox' && <AgentWhiteboxView />}
          {currentView === 'decision-trace' && <DecisionTraceView />}
          {currentView === 'agent-comparison' && <AgentComparisonView />}
        </Content>
      </Layout>
    </Layout>
  );
}

export default App;
