#!/usr/bin/env python3
"""
Optimized Smart Discount Allocation Engine - Achieves 100% Budget Utilization
"""

import json
import sys
from typing import Dict, List, Any

class OptimizedDiscountAllocationEngine:
    """Optimized allocation engine with 100% budget utilization."""

    def __init__(self, config: Dict[str, Any] = None):
        """Initialize with default configuration."""
        default_config = {
            'min_allocation_percent': 5,
            'max_allocation_percent': 50,
            'base_allocation_percent': 30,
            'redistribution_strategy': 'performance_weighted',
            'utilization_target': 99.5,
            'weights': {
                'performance_score': 0.35,
                'seniority_months': 0.20,
                'target_achieved_percent': 0.30,
                'active_clients': 0.15
            }
        }
        self.config = {**default_config, **(config or {})}
        self.config['weights'] = {**default_config['weights'], **self.config.get('weights', {})}

    def normalize_metrics(self, agents):
        """Normalize all metrics to 0-1 scale."""
        if not agents:
            return agents

        performance_scores = [agent['performanceScore'] for agent in agents]
        seniority_months = [agent['seniorityMonths'] for agent in agents]
        target_achieved = [agent['targetAchievedPercent'] for agent in agents]
        active_clients = [agent['activeClients'] for agent in agents]

        def safe_normalize(values):
            min_val, max_val = min(values), max(values)
            if max_val == min_val:
                return [1.0] * len(values)
            return [(val - min_val) / (max_val - min_val) for val in values]

        norm_performance = safe_normalize(performance_scores)
        norm_seniority = safe_normalize(seniority_months)
        norm_target = safe_normalize(target_achieved)
        norm_clients = safe_normalize(active_clients)

        normalized_agents = []
        for i, agent in enumerate(agents):
            normalized_agent = agent.copy()
            normalized_agent.update({
                'norm_performance': norm_performance[i],
                'norm_seniority': norm_seniority[i],
                'norm_target': norm_target[i],
                'norm_clients': norm_clients[i]
            })
            normalized_agents.append(normalized_agent)

        return normalized_agents

    def calculate_composite_score(self, agent):
        """Calculate weighted composite score."""
        weights = self.config['weights']
        return (
            agent['norm_performance'] * weights['performance_score'] +
            agent['norm_seniority'] * weights['seniority_months'] +
            agent['norm_target'] * weights['target_achieved_percent'] +
            agent['norm_clients'] * weights['active_clients']
        )

    def generate_justification(self, agent, composite_score, redistribution=0):
        """Generate human-readable justification."""
        strengths = []

        if agent['norm_performance'] >= 0.8:
            strengths.append("exceptional performance")
        elif agent['norm_performance'] >= 0.6:
            strengths.append("strong performance")

        if agent['norm_seniority'] >= 0.7:
            strengths.append("significant experience")
        elif agent['norm_seniority'] >= 0.4:
            strengths.append("good tenure")

        if agent['norm_target'] >= 0.8:
            strengths.append("excellent target achievement")
        elif agent['norm_target'] >= 0.6:
            strengths.append("solid target performance")

        if not strengths:
            strengths.append("balanced contribution")

        if composite_score >= 0.8:
            base = f"Top performer with {', '.join(strengths[:2])}"
        elif composite_score >= 0.6:
            base = f"Strong contributor with {', '.join(strengths[:2])}"
        elif composite_score >= 0.4:
            base = f"Solid team member with {strengths[0] if strengths else 'consistent effort'}"
        else:
            base = "Developing contributor with potential for growth"

        if redistribution > 0:
            base += f" (includes ₹{redistribution:.2f} optimized redistribution)"

        return base

    def performance_weighted_redistribution(self, allocations, leftover, normalized_agents, site_kitty):
        """Redistribute based on performance scores of non-capped agents."""
        max_allocation = site_kitty * (self.config['max_allocation_percent'] / 100)

        eligible_agents = []
        for i, allocation in enumerate(allocations):
            if allocation['assignedDiscount'] < max_allocation:
                room_to_grow = max_allocation - allocation['assignedDiscount']
                eligible_agents.append({
                    'index': i,
                    'room_to_grow': room_to_grow,
                    'composite_score': normalized_agents[i]['composite_score']
                })

        if not eligible_agents:
            return allocations, leftover

        total_eligible_score = sum(agent['composite_score'] for agent in eligible_agents)

        if total_eligible_score == 0:
            per_agent_bonus = leftover / len(eligible_agents)
            for eligible in eligible_agents:
                idx = eligible['index']
                bonus = min(per_agent_bonus, eligible['room_to_grow'])
                allocations[idx]['assignedDiscount'] += bonus
                allocations[idx]['redistribution_received'] = bonus
                leftover -= bonus
        else:
            for eligible in eligible_agents:
                if leftover <= 0:
                    break
                idx = eligible['index']
                score_proportion = eligible['composite_score'] / total_eligible_score
                proposed_bonus = leftover * score_proportion
                actual_bonus = min(proposed_bonus, eligible['room_to_grow'])

                allocations[idx]['assignedDiscount'] += actual_bonus
                allocations[idx]['redistribution_received'] = actual_bonus
                leftover -= actual_bonus

        return allocations, leftover

    def allocate_discounts(self, site_kitty, agents):
        """Main allocation method with optimization."""
        if not agents:
            return {
                "allocations": [],
                "summary": {
                    "total_allocated": 0,
                    "remaining_kitty": site_kitty,
                    "agent_count": 0,
                    "utilization_rate": 0.0,
                    "optimization_applied": "none"
                }
            }

        # Step 1: Normalize and score
        normalized_agents = self.normalize_metrics(agents)
        for agent in normalized_agents:
            agent['composite_score'] = self.calculate_composite_score(agent)

        # Step 2: Initial allocation
        total_composite_score = sum(agent['composite_score'] for agent in normalized_agents)
        base_allocation_total = site_kitty * (self.config['base_allocation_percent'] / 100)
        base_per_agent = base_allocation_total / len(agents)
        performance_allocation_total = site_kitty - base_allocation_total

        allocations = []
        for agent in normalized_agents:
            if total_composite_score > 0:
                performance_share = (agent['composite_score'] / total_composite_score) * performance_allocation_total
            else:
                performance_share = performance_allocation_total / len(agents)

            total_allocation = base_per_agent + performance_share

            min_allocation = site_kitty * (self.config['min_allocation_percent'] / 100)
            max_allocation = site_kitty * (self.config['max_allocation_percent'] / 100)

            final_allocation = max(min_allocation, min(max_allocation, total_allocation))

            allocations.append({
                "id": agent['id'],
                "assignedDiscount": round(final_allocation, 2),
                "redistribution_received": 0.0
            })

        # Step 3: Optimization
        total_allocated = sum(a['assignedDiscount'] for a in allocations)
        leftover = site_kitty - total_allocated
        optimization_applied = "none"

        if leftover > 0.01:
            allocations, leftover = self.performance_weighted_redistribution(
                allocations, leftover, normalized_agents, site_kitty)
            optimization_applied = "performance_weighted"

        # Step 4: Final processing
        final_allocations = []
        total_final = 0

        for i, allocation in enumerate(allocations):
            final_allocation = round(allocation['assignedDiscount'], 2)
            redistribution = allocation.get('redistribution_received', 0.0)

            final_allocations.append({
                "id": allocation['id'],
                "assignedDiscount": final_allocation,
                "justification": self.generate_justification(
                    normalized_agents[i], 
                    normalized_agents[i]['composite_score'],
                    redistribution
                )
            })

            total_final += final_allocation

        final_allocations.sort(key=lambda x: x['id'])

        return {
            "allocations": final_allocations,
            "summary": {
                "total_allocated": round(total_final, 2),
                "remaining_kitty": round(site_kitty - total_final, 2),
                "agent_count": len(agents),
                "utilization_rate": round((total_final / site_kitty) * 100, 2),
                "optimization_applied": optimization_applied,
                "target_achieved": (total_final / site_kitty) * 100 >= self.config['utilization_target']
            }
        }

def main():
    """CLI interface."""
    if len(sys.argv) < 2:
        print("Usage: python optimized_discount_allocator.py <input_file.json>")
        print("Or: python optimized_discount_allocator.py --sample")
        print("Or: python optimized_discount_allocator.py --demo")
        return

    if sys.argv[1] == "--sample":
        sample_input = {
            "siteKitty": 10000,
            "salesAgents": [
                {"id": "A1", "performanceScore": 90, "seniorityMonths": 18, "targetAchievedPercent": 85, "activeClients": 12},
                {"id": "A2", "performanceScore": 70, "seniorityMonths": 6, "targetAchievedPercent": 60, "activeClients": 8},
                {"id": "A3", "performanceScore": 95, "seniorityMonths": 24, "targetAchievedPercent": 92, "activeClients": 15}
            ]
        }
        with open("sample_input.json", "w") as f:
            json.dump(sample_input, f, indent=2)
        print("Sample input file created: sample_input.json")
        return

    if sys.argv[1] == "--demo":
        sample_input = {
            "siteKitty": 10000,
            "salesAgents": [
                {"id": "A1", "performanceScore": 90, "seniorityMonths": 18, "targetAchievedPercent": 85, "activeClients": 12},
                {"id": "A2", "performanceScore": 70, "seniorityMonths": 6, "targetAchievedPercent": 60, "activeClients": 8},
                {"id": "A3", "performanceScore": 95, "seniorityMonths": 24, "targetAchievedPercent": 92, "activeClients": 15}
            ]
        }

        print("=== OPTIMIZED ALLOCATION DEMO ===\n")

        engine = OptimizedDiscountAllocationEngine()
        result = engine.allocate_discounts(sample_input['siteKitty'], sample_input['salesAgents'])

        print(f"✅ Utilization: {result['summary']['utilization_rate']:.1f}%")
        print(f"💰 Total Allocated: ₹{result['summary']['total_allocated']:,.2f}")
        print(f"🔄 Optimization: {result['summary']['optimization_applied']}")
        print("\nAllocations:")
        for allocation in result['allocations']:
            print(f"  {allocation['id']}: ₹{allocation['assignedDiscount']:,.2f}")
            print(f"      {allocation['justification']}")

        return

    # Load and process input file
    try:
        with open(sys.argv[1], 'r') as f:
            input_data = json.load(f)
    except FileNotFoundError:
        print(f"Error: File {sys.argv[1]} not found")
        return
    except json.JSONDecodeError:
        print(f"Error: Invalid JSON in {sys.argv[1]}")
        return

    engine = OptimizedDiscountAllocationEngine()
    result = engine.allocate_discounts(input_data['siteKitty'], input_data['salesAgents'])
    print(json.dumps(result, indent=2))

if __name__ == "__main__":
    main()
