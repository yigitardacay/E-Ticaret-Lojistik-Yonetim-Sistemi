import math
from abc import ABC, abstractmethod
from datetime import datetime


# Tüm iade talepleri için temel soyut sınıf.
class ReturnRequestBase(ABC):

    VALID_STATUSES = ("REQUESTED", "REVIEWING", "APPROVED", "REJECTED")
    MAX_RETURN_DAYS = 14

    # İade talebinin temel bilgilerini başlatır.
    def __init__(self, return_id, order_id, customer_id, amount, reason, days_since_delivery=0):
        self._return_id = return_id
        self._order_id = order_id
        self._customer_id = customer_id
        self.amount = amount
        self.reason = reason
        self.days_since_delivery = days_since_delivery
        self._status = "REQUESTED"
        self._request_date = datetime.now()
        self._rejection_note = None

    # İade kimliğini döndürür.
    @property
    def return_id(self):
        return self._return_id

    # Sipariş kimliğini döndürür.
    @property
    def order_id(self):
        return self._order_id

    # Müşteri kimliğini döndürür.
    @property
    def customer_id(self):
        return self._customer_id

    # Siparişin orijinal tutarını döndürür.
    @property
    def amount(self):
        return self._amount

    # Tutarı doğrulayarak günceller.
    @amount.setter
    def amount(self, value):
        if not self.is_valid_amount(value):
            raise ValueError("Tutar sonlu ve pozitif bir sayı olmalıdır.")
        self._amount = value

    # Hesaplanan geri ödeme tutarını döndürür.
    @property
    def refund_amount(self):
        return self.calculate_refund_amount()

    # İade talebinin güncel durumunu döndürür.
    @property
    def status(self):
        return self._status

    # Durumu yalnızca geçerli değerlerle günceller.
    def _set_status(self, new_status):
        if new_status not in self.VALID_STATUSES:
            raise ValueError(f"Geçersiz durum: {new_status}. Geçerli durumlar: {self.VALID_STATUSES}")
        self._status = new_status

    # İade sebebini döndürür.
    @property
    def reason(self):
        return self._reason

    # İade sebebini boş olmayacak şekilde günceller.
    @reason.setter
    def reason(self, value):
        if not isinstance(value, str) or not value.strip():
            raise ValueError("İade sebebi boş olmayan bir metin olmalıdır.")
        self._reason = value.strip()

    # Reddedilme notunu döndürür.
    @property
    def rejection_note(self):
        return self._rejection_note

    # Teslimattan bu yana geçen gün sayısını döndürür.
    @property
    def days_since_delivery(self):
        return self._days_since_delivery

    # Teslimattan bu yana geçen gün sayısını doğrular ve günceller.
    @days_since_delivery.setter
    def days_since_delivery(self, value):
        if isinstance(value, bool) or not isinstance(value, int) or value < 0:
            raise ValueError("Teslimattan bu yana geçen gün sayısı negatif olmayan bir tam sayı olmalıdır.")
        self._days_since_delivery = value

    # İade talebinin oluşturulma tarihini döndürür.
    @property
    def request_date(self):
        return self._request_date

    # İade türüne göre geri ödeme tutarını hesaplar.
    @abstractmethod
    def calculate_refund_amount(self):
        pass

    # İade talebinin uygunluk koşullarını denetler.
    @abstractmethod
    def validate_eligibility(self):
        pass

    # İade talebinin tür adını döndürür.
    @abstractmethod
    def get_return_type(self):
        pass

    # Talebi inceleme (REVIEWING) aşamasına alır.
    def start_review(self):
        if self._status != "REQUESTED":
            raise ValueError("Sadece REQUESTED (talep edildi) durumundaki talepler incelemeye alınabilir.")
        self._set_status("REVIEWING")

    # Uygun olan iade talebini onaylar.
    def approve(self):
        if self._status not in ("REQUESTED", "REVIEWING"):
            raise ValueError("Sadece REQUESTED veya REVIEWING durumundaki talepler onaylanabilir.")
        if not self.validate_eligibility():
            raise ValueError("İade talebi onay için uygun değil.")
        self._set_status("APPROVED")

    # İade talebini gerekçe notuyla reddeder.
    def reject(self, rejection_note):
        if self._status not in ("REQUESTED", "REVIEWING"):
            raise ValueError("Sadece REQUESTED veya REVIEWING durumundaki talepler reddedilebilir.")
        if not isinstance(rejection_note, str) or not rejection_note.strip():
            raise ValueError("Red notu boş olmayan bir metin olmalıdır.")
        self._set_status("REJECTED")
        self._rejection_note = rejection_note.strip()

    # İade talebi bilgilerini sözlük formatında döndürür.
    def to_dict(self):
        return {
            "return_id": self.return_id,
            "order_id": self.order_id,
            "customer_id": self.customer_id,
            "amount": self.amount,
            "refund_amount": self.refund_amount,
            "status": self.status,
            "reason": self.reason,
            "rejection_note": self.rejection_note,
            "days_since_delivery": self.days_since_delivery,
            "request_date": self.request_date.isoformat(),
            "return_type": self.get_return_type(),
        }

    # Geçerli tüm iade durumlarını döndürür.
    @classmethod
    def get_valid_statuses(cls):
        return cls.VALID_STATUSES

    # Geçen gün sayısının yasal iade süresinde olup olmadığını kontrol eder.
    @classmethod
    def is_within_return_window(cls, days_since_delivery):
        if isinstance(days_since_delivery, bool) or not isinstance(days_since_delivery, int):
            return False
        return 0 <= days_since_delivery <= cls.MAX_RETURN_DAYS

    # Verilen tutarın sonlu ve pozitif bir sayı olduğunu doğrular.
    @staticmethod
    def is_valid_amount(amount):
        if isinstance(amount, bool) or not isinstance(amount, (int, float)):
            return False
        return math.isfinite(amount) and amount > 0

    # İade talebinin okunabilir metin özetini döndürür.
    def __str__(self):
        return f"[{self.status}] {self.return_id} | Sipariş: {self.order_id} | Tutar: {self.amount} TL"

    # İade talebinin geliştirici odaklı temsilini döndürür.
    def __repr__(self):
        return (
            f"{self.__class__.__name__}(return_id={self.return_id!r}, "
            f"order_id={self.order_id!r}, customer_id={self.customer_id!r}, "
            f"amount={self.amount!r}, status={self.status!r})"
        )