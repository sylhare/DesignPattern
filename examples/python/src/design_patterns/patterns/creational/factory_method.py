from abc import ABC, abstractmethod


class Notification(ABC):
    @abstractmethod
    def send(self, message: str) -> str:
        pass


class EmailNotification(Notification):
    def send(self, message: str) -> str:
        return f"[Email] Sent: {message}"


class SMSNotification(Notification):
    def send(self, message: str) -> str:
        return f"[SMS] Sent: {message}"


class PushNotification(Notification):
    def send(self, message: str) -> str:
        return f"[Push] Sent: {message}"


class NotificationCreator(ABC):
    @abstractmethod
    def create_notification(self) -> Notification:
        pass

    def notify(self, message: str) -> str:
        notification = self.create_notification()
        return notification.send(message)


class EmailNotificationCreator(NotificationCreator):
    def create_notification(self) -> Notification:
        return EmailNotification()


class SMSNotificationCreator(NotificationCreator):
    def create_notification(self) -> Notification:
        return SMSNotification()


class PushNotificationCreator(NotificationCreator):
    def create_notification(self) -> Notification:
        return PushNotification()
