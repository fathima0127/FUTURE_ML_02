import pandas as pd
import os

tickets_data = {
    'Technical': [
        "My server keeps crashing every 2 hours, getting 500 errors",
        "Database connection timeout, application is unresponsive",
        "API returning 404 errors for all endpoints since morning",
        "Cannot deploy code, CI/CD pipeline failing at build stage",
        "Memory leak in production, CPU usage at 100%",
        "SSL certificate expired, website showing security warning",
        "Docker containers restarting in loop, logs show OOM errors",
        "Git merge conflict broke the main branch",
        "Redis cache not responding, sessions are lost",
        "Kubernetes pod stuck in Pending state for 6 hours",
        "VPN connection drops every 15 minutes",
        "Load balancer not distributing traffic evenly",
        "Elasticsearch cluster yellow status, search is slow",
        "Jenkins build failing with Maven dependency errors",
        "PostgreSQL replication lag exceeding 10 minutes",
        "Application throwing NullPointerException in payment module",
        "CDN not caching static assets, page load very slow",
        "Webhook not triggering on new orders",
        "GraphQL query returning incomplete data sets",
        "S3 bucket permissions changed, cannot upload files"
    ],
    'Billing': [
        "Charged twice for the same subscription this month",
        "Invoice shows incorrect amount, should be $99 not $199",
        "Payment failed but money deducted from account",
        "Need to update credit card for auto-renewal",
        "Refund not processed after cancellation 2 weeks ago",
        "Subscription downgraded but still charged premium price",
        "Tax calculation wrong on invoice for EU customer",
        "Cannot download PDF invoice from billing portal",
        "Annual plan discount not applied at checkout",
        "Bank transfer payment not reflecting in account",
        "Billing cycle changed without notification",
        "Extra charges for API calls not in our plan",
        "Need VAT invoice for accounting purposes",
        "Payment gateway timeout during checkout",
        "Auto-renewal disabled but still got charged",
        "Pro-rated refund calculation seems incorrect",
        "Cannot add new payment method, getting error",
        "Invoice sent to wrong email address",
        "Need to change billing currency to EUR",
        "Enterprise discount code not working at checkout"
    ],
    'Account': [
        "Forgot password, reset email not arriving",
        "Account locked after 3 failed login attempts",
        "Cannot change profile picture, upload fails",
        "Two-factor authentication not working with new phone",
        "Need to transfer account ownership to colleague",
        "Account suspended without any notification",
        "Cannot update email address in settings",
        "Team member cannot access shared workspace",
        "SSO login redirecting to wrong domain",
        "Account created twice with same email",
        "Permission denied when accessing admin panel",
        "Need to close account and delete all data",
        "Profile information not saving after update",
        "Cannot invite new team members to project",
        "Account downgrade not reflecting immediately",
        "Login with Google OAuth throwing error",
        "Session expires every 5 minutes automatically",
        "Cannot merge two accounts into one",
        "Role change not updating access permissions",
        "Account verification email link expired"
    ],
    'Feature Request': [
        "Need dark mode option for dashboard",
        "Would like CSV export for all reports",
        "Requesting webhook support for Slack integration",
        "Need bulk upload feature for user management",
        "Would like custom fields in ticket forms",
        "Requesting mobile app for iOS devices",
        "Need API rate limit increase for enterprise",
        "Would like automated backup scheduling",
        "Requesting multi-language support for Spanish",
        "Need audit log for all admin actions",
        "Would like custom dashboard widgets",
        "Requesting SAML 2.0 authentication support",
        "Need integration with Salesforce CRM",
        "Would like keyboard shortcuts for common actions",
        "Requesting data retention policy settings",
        "Need IP whitelisting for API access",
        "Would like custom email templates",
        "Requesting role-based access control",
        "Need real-time collaboration features",
        "Would like AI-powered search suggestions"
    ],
    'General Inquiry': [
        "What are the system requirements for installation",
        "How do I upgrade from Basic to Pro plan",
        "Where can I find API documentation",
        "What is the uptime guarantee for enterprise",
        "How to configure notifications for team",
        "What compliance certifications do you have",
        "How does data migration work from competitors",
        "Where are your data centers located",
        "What is the roadmap for Q3 2024",
        "How to contact sales for custom pricing",
        "What training resources are available",
        "How to set up monitoring alerts",
        "What backup frequency is included",
        "How to generate compliance reports",
        "What is the cancellation policy",
        "How to enable audit logging",
        "What browsers are officially supported",
        "How to request SOC2 audit report",
        "What is the data retention period",
        "How to configure custom domains"
    ]
}

def assign_priority(text, category):
    text_lower = text.lower()

    high_keywords = ['crash', 'down', 'outage', 'failed', 'not working', 'urgent', 
                     'critical', 'security', 'breach', 'leak', 'error', 'timeout',
                     'locked', 'suspended', 'cannot access', 'unresponsive', 'broken']

    medium_keywords = ['slow', 'wrong', 'incorrect', 'issue', 'problem', 'bug',
                       'not reflecting', 'not updating', 'not saving', 'not arriving']

    high_count = sum(1 for kw in high_keywords if kw in text_lower)
    medium_count = sum(1 for kw in medium_keywords if kw in text_lower)

    if high_count >= 2 or any(kw in text_lower for kw in ['crash', 'outage', 'security', 'breach']):
        return 'High'
    elif high_count == 1 or medium_count >= 2 or category in ['Technical', 'Billing']:
        return 'Medium'
    else:
        return 'Low'

def create_dataset():
    dataset = []

    for category, tickets in tickets_data.items():
        for ticket in tickets:
            priority = assign_priority(ticket, category)
            dataset.append({
                'text': ticket,
                'category': category,
                'priority': priority
            })

    additional = [
        {"text": "URGENT: Production system down, losing revenue", "category": "Technical", "priority": "High"},
        {"text": "Security vulnerability found in authentication module", "category": "Technical", "priority": "High"},
        {"text": "Payment gateway integration failing for all customers", "category": "Billing", "priority": "High"},
        {"text": "All user data deleted accidentally, need recovery", "category": "Technical", "priority": "High"},
        {"text": "Login page broken, users cannot access accounts", "category": "Account", "priority": "High"},
        {"text": "Report export taking 30 minutes, very slow", "category": "Technical", "priority": "Medium"},
        {"text": "Invoice email formatting looks wrong on mobile", "category": "Billing", "priority": "Low"},
        {"text": "Would be nice to have emoji support in comments", "category": "Feature Request", "priority": "Low"},
        {"text": "What time zone does the reporting use", "category": "General Inquiry", "priority": "Low"},
        {"text": "How to change my display name in the app", "category": "Account", "priority": "Low"}
    ]
    dataset.extend(additional)

    df = pd.DataFrame(dataset)

    os.makedirs('../dataset', exist_ok=True)
    df.to_csv('../dataset/support_tickets.csv', index=False)

    print(f"Dataset created: {len(df)} tickets")
    print(f"Categories: {df['category'].value_counts().to_dict()}")
    print(f"Priorities: {df['priority'].value_counts().to_dict()}")

    return df

if __name__ == "__main__":
    create_dataset()
