import os
import smtplib
import asyncio
from email.message import EmailMessage
from datetime import datetime, timedelta
from typing import List, Dict, Optional
from sqlalchemy.orm import Session
from models import Alert, UserNotification, UserPreference, UserActivity
from utils.db import SessionLocal
import json

EMAIL_USER = os.getenv("EMAIL_USER", "your_email@gmail.com")
EMAIL_PASS = os.getenv("EMAIL_PASS", "your_app_password")

class EnhancedAlertSystem:
    """Enhanced alert system with notifications, email fallback, and rich metadata"""
    
    SEVERITY_LEVELS = {
        "LOW": {"color": "green", "priority": 1},
        "MEDIUM": {"color": "yellow", "priority": 2},
        "HIGH": {"color": "orange", "priority": 3},
        "CRITICAL": {"color": "red", "priority": 4}
    }
    
    @staticmethod
    def create_enhanced_alert(
        alert_type: str,
        title: str,
        description: str,
        severity: str,
        source: str,
        affected_systems: List[str],
        recommended_actions: List[str],
        metadata: Dict = None
    ) -> Dict:
        """Create a comprehensive alert with rich metadata"""
        
        if severity not in EnhancedAlertSystem.SEVERITY_LEVELS:
            severity = "MEDIUM"
            
        alert_data = {
            "alert_type": alert_type,
            "title": title,
            "description": description,
            "severity": severity,
            "source": source,
            "affected_systems": affected_systems,
            "recommended_actions": recommended_actions,
            "metadata": metadata or {},
            "timestamp": datetime.utcnow(),
            "is_resolved": False,
            "notification_sent": False
        }
        
        # Save to database
        db = SessionLocal()
        try:
            alert = Alert(
                alert_type=alert_type,
                description=json.dumps(alert_data),
                level=severity,
                timestamp=datetime.utcnow()
            )
            db.add(alert)
            db.commit()
            alert_data["id"] = alert.id
            
            # Trigger notifications
            asyncio.create_task(
                EnhancedAlertSystem.process_notifications(alert_data)
            )
            
        except Exception as e:
            print(f"Error creating alert: {e}")
        finally:
            db.close()
            
        return alert_data
    
    @staticmethod
    async def process_notifications(alert_data: Dict):
        """Process notifications based on user preferences and activity"""
        
        db = SessionLocal()
        try:
            # Get active users
            active_users = db.query(UserActivity).filter(
                UserActivity.last_activity > datetime.utcnow() - timedelta(minutes=5)
            ).all()
            
            # Send in-app notifications to active users
            for user in active_users:
                notification = UserNotification(
                    user_id=user.user_id,
                    alert_id=alert_data["id"],
                    type="in_app",
                    message=EnhancedAlertSystem.format_notification_message(alert_data),
                    is_read=False,
                    timestamp=datetime.utcnow()
                )
                db.add(notification)
            
            # Send email to inactive users or based on preferences
            inactive_users = db.query(UserPreference).filter(
                UserPreference.user_id.notin_([u.user_id for u in active_users])
            ).all()
            
            for user_pref in inactive_users:
                if user_pref.email_notifications:
                    await EnhancedAlertSystem.send_email_notification(
                        user_pref.user_email,
                        alert_data
                    )
            
            db.commit()
            
        except Exception as e:
            print(f"Error processing notifications: {e}")
        finally:
            db.close()
    
    @staticmethod
    def format_notification_message(alert_data: Dict) -> str:
        """Format alert for notification display"""
        return f"""
🚨 {alert_data['severity']} Alert: {alert_data['title']}

{alert_data['description']}

Affected Systems: {', '.join(alert_data['affected_systems'])}

Recommended Actions:
{chr(10).join(f'• {action}' for action in alert_data['recommended_actions'])}

Time: {alert_data['timestamp'].strftime('%Y-%m-%d %H:%M:%S')}
        """.strip()
    
    @staticmethod
    async def send_email_notification(email: str, alert_data: Dict):
        """Send detailed email notification"""
        
        subject = f"🚨 {alert_data['severity']} Alert: {alert_data['title']}"
        
        html_content = f"""
        <html>
        <body style="font-family: Arial, sans-serif; background-color: #f5f5f5; padding: 20px;">
            <div style="max-width: 600px; margin: 0 auto; background: white; border-radius: 10px; overflow: hidden; box-shadow: 0 4px 6px rgba(0,0,0,0.1);">
                <div style="background: {'#dc2626' if alert_data['severity'] == 'CRITICAL' else '#ea580c' if alert_data['severity'] == 'HIGH' else '#ca8a04' if alert_data['severity'] == 'MEDIUM' else '#16a34a'}; color: white; padding: 20px; text-align: center;">
                    <h1 style="margin: 0; font-size: 24px;">{alert_data['severity']} Security Alert</h1>
                    <p style="margin: 5px 0 0 0; opacity: 0.9;">{alert_data['title']}</p>
                </div>
                
                <div style="padding: 30px;">
                    <h2 style="color: #374151; margin-bottom: 15px;">Alert Details</h2>
                    <p style="color: #6b7280; line-height: 1.6; margin-bottom: 20px;">{alert_data['description']}</p>
                    
                    <div style="background: #f9fafb; padding: 15px; border-radius: 8px; margin-bottom: 20px;">
                        <h3 style="color: #374151; margin-bottom: 10px;">Affected Systems</h3>
                        <ul style="color: #6b7280; margin: 0; padding-left: 20px;">
                            {''.join(f'<li>{system}</li>' for system in alert_data['affected_systems'])}
                        </ul>
                    </div>
                    
                    <div style="background: #fef3c7; padding: 15px; border-radius: 8px; margin-bottom: 20px;">
                        <h3 style="color: #92400e; margin-bottom: 10px;">Recommended Actions</h3>
                        <ol style="color: #92400e; margin: 0; padding-left: 20px;">
                            {''.join(f'<li>{action}</li>' for action in alert_data['recommended_actions'])}
                        </ol>
                    </div>
                    
                    <div style="border-top: 1px solid #e5e7eb; padding-top: 15px; color: #9ca3af; font-size: 14px;">
                        <p>Alert generated at: {alert_data['timestamp'].strftime('%Y-%m-%d %H:%M:%S UTC')}</p>
                        <p>Source: {alert_data['source']}</p>
                    </div>
                </div>
            </div>
        </body>
        </html>
        """
        
        msg = EmailMessage()
        msg["Subject"] = subject
        msg["From"] = EMAIL_USER
        msg["To"] = email
        msg.set_content(html_content, subtype='html')
        
        try:
            with smtplib.SMTP_SSL("smtp.gmail.com", 465) as smtp:
                smtp.login(EMAIL_USER, EMAIL_PASS)
                smtp.send_message(msg)
                print(f"[+] Email sent to {email}")
        except Exception as e:
            print(f"[!] Failed to send email: {e}")
    
    @staticmethod
    def get_user_notifications(user_id: int, limit: int = 50) -> List[Dict]:
        """Get notifications for a specific user"""
        
        db = SessionLocal()
        try:
            notifications = db.query(UserNotification).filter(
                UserNotification.user_id == user_id
            ).order_by(UserNotification.timestamp.desc()).limit(limit).all()
            
            return [{
                "id": n.id,
                "type": n.type,
                "message": n.message,
                "is_read": n.is_read,
                "timestamp": n.timestamp.isoformat(),
                "alert_data": json.loads(n.alert.description) if n.alert else None
            } for n in notifications]
            
        except Exception as e:
            print(f"Error getting notifications: {e}")
            return []
        finally:
            db.close()
    
    @staticmethod
    def mark_notification_read(notification_id: int):
        """Mark a notification as read"""
        
        db = SessionLocal()
        try:
            notification = db.query(UserNotification).filter(
                UserNotification.id == notification_id
            ).first()
            
            if notification:
                notification.is_read = True
                db.commit()
                
        except Exception as e:
            print(f"Error marking notification read: {e}")
        finally:
            db.close()

# Alert factory methods
class AlertFactory:
    """Factory methods for creating specific types of alerts"""
    
    @staticmethod
    def create_data_leak_alert(filename: str, findings: List[str], severity: str = "HIGH"):
        """Create a data leak alert"""
        return EnhancedAlertSystem.create_enhanced_alert(
            alert_type="DATA_LEAK",
            title=f"Sensitive Data Detected in {filename}",
            description=f"Critical sensitive data patterns found in uploaded file: {filename}",
            severity=severity,
            source="DLP Scanner",
            affected_systems=["File Upload System", "Data Classification Engine"],
            recommended_actions=[
                "Review the flagged file immediately",
                "Quarantine the file if necessary",
                "Investigate the source of the file",
                "Update data handling policies if needed"
            ],
            metadata={
                "filename": filename,
                "findings": findings,
                "file_size": "N/A",
                "upload_source": "User Upload"
            }
        )
    
    @staticmethod
    def create_malware_alert(filename: str, malware_type: str, severity: str = "CRITICAL"):
        """Create a malware detection alert"""
        return EnhancedAlertSystem.create_enhanced_alert(
            alert_type="MALWARE_DETECTED",
            title=f"Malware Detected: {malware_type}",
            description=f"Malicious file detected: {filename} contains {malware_type}",
            severity=severity,
            source="Malware Scanner",
            affected_systems=["File Upload System", "Malware Detection Engine", "Quarantine System"],
            recommended_actions=[
                "Immediately quarantine the file",
                "Scan related systems for similar threats",
                "Update malware signatures",
                "Review upload policies"
            ],
            metadata={
                "filename": filename,
                "malware_type": malware_type,
                "threat_level": "High",
                "quarantine_status": "Pending"
            }
        )
    
    @staticmethod
    def create_anomaly_alert(username: str, anomaly_type: str, score: int):
        """Create a behavioral anomaly alert"""
        return EnhancedAlertSystem.create_enhanced_alert(
            alert_type="BEHAVIORAL_ANOMALY",
            title=f"Suspicious Activity Detected for {username}",
            description=f"Unusual behavior pattern detected with anomaly score: {score}",
            severity="HIGH" if score > 80 else "MEDIUM",
            source="Behavioral Analysis Engine",
            affected_systems=["User Authentication", "Session Management", "Anomaly Detection"],
            recommended_actions=[
                "Review user activity logs",
                "Verify user identity",
                "Consider temporary account restrictions",
                "Investigate potential compromise"
            ],
            metadata={
                "username": username,
                "anomaly_score": score,
                "anomaly_type": anomaly_type,
                "risk_level": "High" if score > 80 else "Medium"
            }
        )
