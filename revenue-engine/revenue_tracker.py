"""
Quantum Revenue Engine - Multi-stream revenue tracking and optimization
Tracks, monitors, and optimizes revenue across all product lines
Author: Garrett Carroll
Date: December 2025
"""

import json
from datetime import datetime, timedelta
from typing import Dict, List, Optional
from dataclasses import dataclass, asdict, field
from enum import Enum


class RevenueStream(Enum):
    """Revenue stream types"""
    SAAS_SUBSCRIPTION = "saas_subscription"
    USAGE_BASED = "usage_based"
    ENTERPRISE_LICENSE = "enterprise_license"
    MARKETPLACE = "marketplace"


@dataclass
class RevenueMetric:
    """Individual revenue metric"""
    stream_type: RevenueStream
    amount: float
    currency: str = "USD"
    timestamp: str = field(default_factory=lambda: datetime.utcnow().isoformat())
    source_product: str = ""


@dataclass
class ProductRevenue:
    """Product revenue tracking"""
    product_id: str
    product_name: str
    pricing_tier_min: float
    pricing_tier_max: float
    monthly_recurring_revenue: float
    active_customers: int = 0
    churn_rate: float = 0.0
    lifetime_value: float = 0.0
    revenue_history: List[RevenueMetric] = field(default_factory=list)


class QuantumRevenueEngine:
    """Advanced revenue tracking and optimization engine"""
    
    def __init__(self):
        self.products: Dict[str, ProductRevenue] = {}
        self.total_revenue_history: List[RevenueMetric] = []
        self.created_at = datetime.utcnow()
    
    def register_product(self, product_id: str, product_name: str, 
                        pricing_min: float, pricing_max: float,
                        target_mrr: float) -> ProductRevenue:
        """Register a new product in the revenue engine"""
        
        product = ProductRevenue(
            product_id=product_id,
            product_name=product_name,
            pricing_tier_min=pricing_min,
            pricing_tier_max=pricing_max,
            monthly_recurring_revenue=target_mrr
        )
        
        self.products[product_id] = product
        print(f"✓ Registered: {product_name}")
        print(f"  Target MRR: ${target_mrr:,.2f}")
        print(f"  Annual Run Rate: ${target_mrr * 12:,.2f}")
        
        return product
    
    def record_transaction(self, product_id: str, amount: float,
                          stream_type: RevenueStream = RevenueStream.SAAS_SUBSCRIPTION) -> bool:
        """Record a revenue transaction"""
        
        if product_id not in self.products:
            return False
        
        metric = RevenueMetric(
            stream_type=stream_type,
            amount=amount,
            source_product=product_id
        )
        
        self.products[product_id].revenue_history.append(metric)
        self.total_revenue_history.append(metric)
        
        return True
    
    def update_customer_count(self, product_id: str, customer_count: int) -> bool:
        """Update active customer count for a product"""
        
        if product_id not in self.products:
            return False
        
        self.products[product_id].active_customers = customer_count
        return True
    
    def calculate_churn_rate(self, product_id: str, previous_customers: int,
                            current_customers: int, period_days: int = 30) -> float:
        """Calculate churn rate for a product"""
        
        if previous_customers == 0:
            return 0.0
        
        churned = max(0, previous_customers - current_customers)
        churn_rate = (churned / previous_customers) * 100
        
        if product_id in self.products:
            self.products[product_id].churn_rate = churn_rate
        
        return churn_rate
    
    def calculate_ltv(self, product_id: str, avg_monthly_revenue: float,
                     avg_customer_lifespan_months: int = 24) -> float:
        """Calculate lifetime value for a product"""
        
        ltv = avg_monthly_revenue * avg_customer_lifespan_months
        
        if product_id in self.products:
            self.products[product_id].lifetime_value = ltv
        
        return ltv
    
    def get_product_summary(self, product_id: str) -> Optional[Dict]:
        """Get revenue summary for a specific product"""
        
        if product_id not in self.products:
            return None
        
        product = self.products[product_id]
        total_transactions = sum(m.amount for m in product.revenue_history)
        
        return {
            "product_id": product.product_id,
            "product_name": product.product_name,
            "target_mrr": product.monthly_recurring_revenue,
            "annual_run_rate": product.monthly_recurring_revenue * 12,
            "active_customers": product.active_customers,
            "churn_rate": f"{product.churn_rate:.2f}%",
            "lifetime_value": f"${product.lifetime_value:,.2f}",
            "total_recorded_revenue": f"${total_transactions:,.2f}",
            "pricing_range": f"${product.pricing_tier_min} - ${product.pricing_tier_max}/month"
        }
    
    def get_portfolio_summary(self) -> Dict:
        """Get summary of entire revenue portfolio"""
        
        total_mrr = sum(p.monthly_recurring_revenue for p in self.products.values())
        total_arr = total_mrr * 12
        total_customers = sum(p.active_customers for p in self.products.values())
        avg_churn = sum(p.churn_rate for p in self.products.values()) / len(self.products) if self.products else 0
        
        return {
            "total_products": len(self.products),
            "total_mrr": f"${total_mrr:,.2f}",
            "total_arr": f"${total_arr:,.2f}",
            "total_active_customers": total_customers,
            "average_churn_rate": f"{avg_churn:.2f}%",
            "portfolio": [self.get_product_summary(pid) for pid in self.products.keys()]
        }
    
    def project_revenue(self, months: int = 12) -> Dict:
        """Project revenue for next N months"""
        
        projections = []
        current_date = datetime.utcnow()
        
        for month in range(1, months + 1):
            projection_date = current_date + timedelta(days=30 * month)
            
            # Calculate projection considering churn
            total_projected = 0
            for product in self.products.values():
                # Simple projection: MRR adjusted for churn
                churn_factor = 1 - (product.churn_rate / 100)
                projected_mrr = product.monthly_recurring_revenue * (churn_factor ** month)
                total_projected += projected_mrr
            
            projections.append({
                "month": month,
                "date": projection_date.isoformat(),
                "projected_mrr": f"${total_projected:,.2f}",
                "projected_arr": f"${total_projected * 12:,.2f}"
            })
        
        return {
            "projection_period_months": months,
            "projections": projections
        }
    
    def export_report(self, filepath: str) -> bool:
        """Export revenue report to JSON file"""
        
        try:
            report = {
                "generated_at": datetime.utcnow().isoformat(),
                "portfolio_summary": self.get_portfolio_summary(),
                "revenue_projections": self.project_revenue(12),
                "products": {
                    pid: asdict(product) for pid, product in self.products.items()
                }
            }
            
            # Convert lists to JSON-serializable format
            report_json = json.dumps(report, indent=2, default=str)
            
            with open(filepath, 'w') as f:
                f.write(report_json)
            
            return True
        except Exception as e:
            print(f"✗ Error exporting report: {str(e)}")
            return False


if __name__ == "__main__":
    # Example usage
    engine = QuantumRevenueEngine()
    
    # Register products
    engine.register_product(
        "mesh-messenger",
        "Zero-Human Mesh Messenger",
        9.0, 99.0, 14500.0
    )
    
    engine.register_product(
        "governance-platform",
        "Zero-Human AI Governance Platform",
        299.0, 1999.0, 50000.0
    )
    
    # Update metrics
    engine.update_customer_count("mesh-messenger", 2000)
    engine.update_customer_count("governance-platform", 50)
    
    # Calculate churn
    engine.calculate_churn_rate("mesh-messenger", 2100, 2000)
    engine.calculate_churn_rate("governance-platform", 52, 50)
    
    # Calculate LTV
    engine.calculate_ltv("mesh-messenger", 72.50, 24)  # $7.25/customer/month
    engine.calculate_ltv("governance-platform", 1000, 24)
    
    # Print portfolio summary
    print("\n" + "="*60)
    print("PORTFOLIO REVENUE SUMMARY")
    print("="*60)
    
    summary = engine.get_portfolio_summary()
    print(f"Total Products: {summary['total_products']}")
    print(f"Total MRR: {summary['total_mrr']}")
    print(f"Total ARR: {summary['total_arr']}")
    print(f"Total Active Customers: {summary['total_active_customers']}")
    print(f"Average Churn Rate: {summary['average_churn_rate']}")
    
    # Export report
    engine.export_report("revenue_report.json")
    print(f"\n✓ Report exported to revenue_report.json")
