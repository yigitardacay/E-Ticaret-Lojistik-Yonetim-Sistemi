from abc import ABC, abstractmethod
from datetime import datetime
import math


class ReturnRequestBase(ABC):

    VALID_STATUSES = ("REQUESTED", "REVIEWING", "APPROVED", "REJECTED")
    MAX_RETURN_DAYS = 14

    def __init__(self, return_id, order_id, customer_id, amount, reason, days_since_delivery=0):
        self._return_id = return_id
        self._order_id = order_id
        self._customer_id = customer_id
        self.amount = amount
        self.reason = reason
        self.days_since_delivery = days_since_delivery
        self._status = "REQUESTED"
        self._created_at = datetime.now()
        self._rejection_note = None

    @property
    def return_id(self):
        return self._return_id

    @property
    def order_id(self):
        return self._order_id

    @property
    def customer_id(self):
        return self._customer_id

    @property
    def amount(self):
        return self._amount

    @amount.setter
    def amount(self, value):
        if not self.is_valid_amount(value):
            raise ValueError("Tutar pozitif bir sayı olmalıdır.")
        self._amount = value

    @property
    def status(self):
        return self._status

    def _set_status(self, new_status):
        if new_status not in self.VALID_STATUSES:
            raise ValueError(f"Geçersiz durum: {new_status}. Geçerli durumlar: {self.VALID_STATUSES}")
        self._status = new_status

    @property
    def reason(self):
        return self._reason

    @reason.setter
    def reason(self, value):
        if not isinstance(value, str) or not value.strip():
            raise ValueError("İade sebebi boş olmayan bir metin olmalıdır.")
        self._reason = value.strip()

    @property
    def rejection_note(self):
        return self._rejection_note

    @property
    def days_since_delivery(self):
        return self._days_since_delivery

    @days_since_delivery.setter
    def days_since_delivery(self, value):
        if isinstance(value, bool) or not isinstance(value, int) or value < 0:
            raise ValueError("Teslimattan bu yana geçen gün sayısı negatif olmayan bir tam sayı olmalıdır.")
        self._days_since_delivery = value

    @property
    def created_at(self):
        return self._created_at

    @abstractmethod
    def calculate_refund_amount(self):
        pass

    @abstractmethod
    def validate_eligibility(self):
        pass

    @abstractmethod
    def get_return_type(self):
        pass

    def start_review(self):
        if self._status != "REQUESTED":
            raise ValueError("Sadece talep edilmiş durumundaki talepler incelemeye alınabilir.")
        self._set_status("REVIEWING")

    def approve(self):
        if self._status not in ("REQUESTED", "REVIEWING"):
            raise ValueError("Sadece talep edilmiş veya incelemekte olan durumundaki talepler onaylanabilir.")
        if not self.validate_eligibility():
            raise ValueError("İade talebi onay için uygun değil.")
        self._set_status("APPROVED")

    def reject(self, rejection_note):
        if self._status not in ("REQUESTED", "REVIEWING"):
            raise ValueError("Sadece talep edilmiş veya incelemekte olan durumundaki talepler reddedilebilir.")
        self._set_status("REJECTED")
        self._rejection_note = rejection_note.strip()

    def to_dict(self):
        return {
            "return_id": self.return_id,
            "order_id": self.order_id,
            "customer_id": self.customer_id,
            "amount": self.amount,
            "status": self.status,
            "reason": self.reason,
            "rejection_note": self.rejection_note,
            "days_since_delivery": self.days_since_delivery,
            "created_at": self.created_at.isoformat(),
            "return_type": self.get_return_type(),
            "refund_amount": self.calculate_refund_amount(),
        }

    @classmethod
    def get_valid_statuses(cls):
        return cls.VALID_STATUSES

    @classmethod
    def is_within_return_window(cls, days_since_delivery):
        if isinstance(days_since_delivery, bool) or not isinstance(days_since_delivery, int):
            return False
        return 0 <= days_since_delivery <= cls.MAX_RETURN_DAYS

    @staticmethod
    def is_valid_amount(amount):
        if isinstance(amount, bool) or not isinstance(amount, (int, float)) or amount <= 0:
            return False
        return math.isfinite(amount) and amount > 0

    def __str__(self):
        return f"[{self.status}] {self.return_id} | Sipariş: {self.order_id} | Tutar: {self.amount} TL"

    def __repr__(self):
        return (
            f"{self.__class__.__name__}(return_id={self.return_id!r}, "
            f"order_id={self.order_id!r}, customer_id={self.customer_id!r}, "
            f"amount={self.amount!r}, status={self.status!r})"
        )