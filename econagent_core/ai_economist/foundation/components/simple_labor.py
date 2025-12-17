# Copyright (c) 2021, salesforce.com, inc.
# All rights reserved.
# SPDX-License-Identifier: BSD-3-Clause
# For full license text, see the LICENSE file in the repo root
# or https://opensource.org/licenses/BSD-3-Clause

"""
SimpleLabor Component

======== 劳动与技能增长逻辑说明（适用于所有Agent，未来模拟需保持一致）========

1. 【劳动时长动态调整】
   - 基础劳动时长由 action 决定
   - 根据 agent 的财富/收入比动态调整：
     * 财富收入比 < 3：劳动调整系数 = 1.3（低财富，需要多工作）
     * 财富收入比 3-10：劳动调整系数 = 1.0（中等财富，正常工作）
     * 财富收入比 > 10：劳动调整系数 = 0.8（高财富，可以少工作）
   - 高失业率环境下增加劳动意愿（失业恐惧因子）

2. 【技能增长机制】（Learning by Doing）
   - 技能增长与劳动时长正相关
   - 基础增长率：每小时劳动增加 0.0001 技能点
   - 技能越高，增长越慢（边际递减）
   - 失业时技能会缓慢下降（-2%）

3. 【职业等级阈值】
   - L1 初级：技能 < 1.3
   - L2 中级：技能 1.3 - 1.6
   - L3 高级：技能 >= 1.6

================================================================
"""

import numpy as np

from ai_economist.foundation.base.base_component import (
    BaseComponent,
    component_registry,
)


@component_registry.add
class SimpleLabor(BaseComponent):
    """
    Allows Agents to select a level of labor, which earns income based on skill.

    Labor is "simple" because this simplfies labor to a choice along a 1D axis. More
    concretely, this component adds 100 labor actions, each representing a choice of
    how many hours to work, e.g. action 50 represents doing 50 hours of work; each
    Agent earns income proportional to the product of its labor amount (representing
    hours worked) and its skill (representing wage), with higher skill and higher labor
    yielding higher income.

    This component is intended to be used with the 'PeriodicBracketTax' component and
    the 'one-step-economy' scenario.

    Args:
        mask_first_step (bool): Defaults to True. If True, masks all non-0 labor
            actions on the first step of the environment. When combined with the
            intended component/scenario, the first env step is used to set taxes
            (via the 'redistribution' component) and the second step is used to
            select labor (via this component).
        payment_max_skill_multiplier (float): When determining the skill level of
            each Agent, sampled skills are clipped to this maximum value.
    """

    name = "SimpleLabor"
    required_entities = ["Coin"]
    agent_subclasses = ["BasicMobileAgent"]

    def __init__(
        self,
        *base_component_args,
        mask_first_step=True,
        labor_step=1,
        num_labor_hours=168,
        payment_max_skill_multiplier=3,
        pareto_param=4.0,
        scale_obs=True,
        **base_component_kwargs
    ):
        super().__init__(*base_component_args, **base_component_kwargs)

        # This defines the size of the action space (the max # hours an agent can work).
        self.num_labor_hours = num_labor_hours  # max 100 hours
        self.labor_step = labor_step
        self.n_actions = int(self.num_labor_hours//self.labor_step)
        assert isinstance(mask_first_step, bool)
        self.mask_first_step = mask_first_step
        self.scale_obs = scale_obs

        self.is_first_step = True
        self.common_mask_on = {
            agent.idx: np.ones((self.n_actions,)) for agent in self.world.agents
        }
        self.common_mask_off = {
            agent.idx: np.zeros((self.n_actions,)) for agent in self.world.agents
        }

        # Skill distribution
        self.pareto_param = float(pareto_param)
        assert self.pareto_param > 0
        self.payment_max_skill_multiplier = float(payment_max_skill_multiplier)
        pmsm = self.payment_max_skill_multiplier
        num_agents = len(self.world.agents)
        # Generate a batch (1000) of num_agents (sorted/clipped) Pareto samples.
        pareto_samples = np.random.pareto(self.pareto_param, size=(1000, num_agents))
        clipped_skills = np.minimum(pmsm, (pmsm - 1) * pareto_samples + 1)
        sorted_clipped_skills = np.sort(clipped_skills, axis=1)
        # The skill level of the i-th skill-ranked agent is the average of the
        # i-th ranked samples throughout the batch.
        self.skills = sorted_clipped_skills.mean(axis=0)

    def get_additional_state_fields(self, agent_cls_name):
        if agent_cls_name == "BasicMobileAgent":
            return {"skill": 0, 'expected skill': 0, "production": 0}
        return {}

    def additional_reset_steps(self):
        self.is_first_step = True
        for agent in self.world.agents:
            agent.state["skill"] = self.skills[agent.idx]
            agent.state["expected skill"] = self.skills[agent.idx]
        # self.set_offer()

    def get_n_actions(self, agent_cls_name):
        if agent_cls_name == "BasicMobileAgent":
            return self.n_actions
        return None

    def generate_masks(self, completions=0):
        if self.is_first_step:
            self.is_first_step = False
            if self.mask_first_step:
                return self.common_mask_off

        return self.common_mask_on

    def _calculate_labor_adjustment(self, agent):
        """
        计算劳动时长调整系数

        推理逻辑（适用于所有Agent，未来模拟需保持一致）：
        1. 财富收入比 < 3：系数 = 1.3（低财富，需要多工作保障生活）
        2. 财富收入比 3-10：系数 = 1.0（中等财富，正常工作）
        3. 财富收入比 > 10：系数 = 0.8（高财富，可以减少工作享受生活）
        4. 高失业率环境：增加失业恐惧因子
        """
        wealth = agent.inventory.get("Coin", 0)
        income = agent.income.get("Coin", 0)

        # 使用上期收入或技能估算的收入
        if income <= 0:
            income = agent.state.get("skill", 1.0) * 80  # 假设80小时标准工作

        wealth_income_ratio = wealth / max(income, 1)

        # 财富收入比调整
        if wealth_income_ratio < 3:
            adjustment = 1.3  # 低财富，多工作
        elif wealth_income_ratio <= 10:
            adjustment = 1.0  # 中等财富，正常
        else:
            adjustment = 0.8  # 高财富，可以少工作

        # 失业恐惧因子（根据环境失业率）
        unemployment_rate = getattr(self.world, 'unemployment_rate', 0.05)
        if hasattr(self.world, 'unemployment') and len(self.world.unemployment) > 0:
            year = max(0, (self.world.timestep - 1) // self.world.period)
            if year < len(self.world.unemployment):
                unemployment_rate = self.world.unemployment[year] / max(len(self.world.agents), 1)

        unemployment_fear = 1.0 + unemployment_rate * 0.5  # 失业率高时增加工作意愿

        return adjustment * unemployment_fear

    def _update_skill_from_labor(self, agent, hours_worked):
        """
        根据劳动时长更新技能（Learning by Doing）

        推理逻辑（适用于所有Agent，未来模拟需保持一致）：
        1. 基础技能增长率：每小时劳动增加 0.0001 技能点
        2. 边际递减：技能越高，增长越慢
           - skill < 1.3 (L1)：增长系数 = 1.0
           - skill 1.3-1.6 (L2)：增长系数 = 0.7
           - skill >= 1.6 (L3)：增长系数 = 0.4
        3. 技能上限：3.0（payment_max_skill_multiplier）
        """
        current_skill = agent.state.get("skill", 1.0)
        base_gain_rate = 0.0001  # 每小时基础增长

        # 边际递减系数
        if current_skill < 1.3:
            diminishing_factor = 1.0
        elif current_skill < 1.6:
            diminishing_factor = 0.7
        else:
            diminishing_factor = 0.4

        # 计算技能增长
        skill_gain = hours_worked * base_gain_rate * diminishing_factor

        # 添加随机波动（±20%）
        skill_gain *= (1 + np.random.uniform(-0.2, 0.2))

        # 更新技能（不超过上限）
        new_skill = min(
            self.payment_max_skill_multiplier,
            current_skill + skill_gain
        )
        agent.state["skill"] = new_skill

        return skill_gain

    def component_step(self):

        agent_labors = []
        for agent in self.world.get_random_order_agents():

            action = agent.get_component_action(self.name)

            if action == 0:  # NO-OP.
                # Agent is not interacting with this component.
                agent_labors.append(0)
                continue

            if 1 <= action <= int(self.num_labor_hours//self.labor_step):  # set reopening phase

                # 基础劳动时长
                base_hours = action * self.labor_step

                # 动态调整劳动时长（基于财富/收入比和失业率）
                labor_adjustment = self._calculate_labor_adjustment(agent)
                hours_worked = int(min(self.num_labor_hours, base_hours * labor_adjustment))

                agent.state["endogenous"]["Labor"] = hours_worked
                agent_labors.append(hours_worked)

                payoff = hours_worked * agent.state["skill"]
                agent.income["Coin"] = payoff
                agent.state["production"] += payoff
                agent.inventory["Coin"] += payoff

                agent.inventory["Products"] = agent.inventory["Coin"]/(self.world.price[-1]+1e-8)

                # 技能增长（Learning by Doing）
                self._update_skill_from_labor(agent, hours_worked)

            else:
                # If action > num_labor_hours, this is an error.
                raise ValueError

        total_labor = np.sum(agent_labors)
        total_supply = total_labor * self.world.productivity_per_labor
        year = (self.world.timestep-1)//self.world.period
        self.world.total_products += total_supply
        if year >= len(self.world.nominal_gdp):
            self.world.nominal_gdp.append(0)
            self.world.real_gdp.append(0)
            self.world.unemployment.append(0)
        self.world.nominal_gdp[year] += total_supply*self.world.price[-1]
        self.world.real_gdp[year] += total_supply*self.world.price[0]
        self.world.unemployment[year] += np.sum(np.array(agent_labors)<1)
        if (self.world.timestep % self.world.period == 0) and (self.world.timestep > self.world.period):
            this_year_unemployment = self.world.unemployment[year]
            last_year_unemployment = self.world.unemployment[year-1]
            year_inflation = (this_year_unemployment - last_year_unemployment)/(last_year_unemployment+1e-8)
            self.world.unemployment_rate_inflation.append(year_inflation)
            
            this_year_nominal_gdp = self.world.nominal_gdp[year]
            last_year_nominal_gdp = self.world.nominal_gdp[year-1]
            year_inflation = (this_year_nominal_gdp - last_year_nominal_gdp)/(last_year_nominal_gdp+1e-8)
            self.world.nominal_gdp_inflation.append(year_inflation)
            
            this_year_real_gdp = self.world.real_gdp[year]
            last_year_real_gdp = self.world.real_gdp[year-1]
            year_inflation = (this_year_real_gdp - last_year_real_gdp)/(last_year_real_gdp+1e-8)
            self.world.real_gdp_inflation.append(year_inflation)
        
        if (self.world.timestep % self.world.period == 1) and (self.world.timestep > self.world.period):
            for agent in self.world.agents:
                agent.state["endogenous"]['age'] += 1
        for agent in self.world.agents:
            if agent.get_component_action(self.name):
                agent.state["endogenous"]['job'] = agent.state["endogenous"]['offer']
            else:
                agent.state["endogenous"]['job'] = 'Unemployment'
                agent.state["expected skill"] *= (1 - 0.02)
        

    def generate_observations(self):
        obs_dict = dict()
        for agent in self.world.agents:
            obs_dict[str(agent.idx)] = {
                "skill": agent.state["skill"] / self.payment_max_skill_multiplier if self.scale_obs else agent.state["skill"],
                'labor': agent.state["endogenous"]["Labor"],
                'age': agent.state["endogenous"]['age']/60,
            }
        return obs_dict
