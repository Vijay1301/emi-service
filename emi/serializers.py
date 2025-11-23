from rest_framework import serializers
from django.contrib.auth import authenticate
from .models import User
from rest_framework_simplejwt.tokens import RefreshToken
from .models import Bankdetails, EMI, EMIPaymentHistory
from datetime import timedelta


class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ["id", "email", "created_at"]
        read_only_fields = ["id", "created_at"]


class RegisterSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, min_length=8)

    class Meta:
        model = User
        fields = ["email", "password"]

    def create(self, validated_data):
        password = validated_data.pop("password")
        user = User.objects.create_user(password=password, **validated_data)
        return user


class LoginSerializer(serializers.Serializer):
    email = serializers.CharField()
    password = serializers.CharField(write_only=True)

    def validate(self, data):
        email = data.get("email")
        password = data.get("password")
        if email and password:
            user = authenticate(
                request=self.context.get("request"), email=email, password=password
            )
            if not user:
                raise serializers.ValidationError("Invalid credentials")
        else:
            raise serializers.ValidationError("Must include email and password")
        data["user"] = user
        return data


def get_tokens_for_user(user):
    refresh = RefreshToken.for_user(user)

    # Remove exp & jti if you don't want expiry in token payload
    if "exp" in refresh.payload:
        del refresh.payload["exp"]
    if "jti" in refresh.payload:
        del refresh.payload["jti"]

    # Add custom claims
    refresh["email"] = user.email

    return {
        "access_token": str(refresh.access_token),
        "refresh_token": str(refresh),
    }


class BankAccountSerializer(serializers.ModelSerializer):
    class Meta:
        model = Bankdetails
        fields = [
            "id",
            "account_holder_name",
            "bank_name",
            "account_number",
            "ifsc_code",
            "branch_name",
        ]


class BankAccountCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Bankdetails
        fields = [
            "account_holder_name",
            "bank_name",
            "account_number",
            "ifsc_code",
            "branch_name",
        ]

    def create(self, validated_data):
        user = self.context["request"].user
        bank = Bankdetails.objects.create(user=user, **validated_data)

        return bank


class BankAccountSerializer(serializers.ModelSerializer):
    class Meta:
        model = Bankdetails
        fields = [
            "id",
            "account_holder_name",
            "account_number",
            "ifsc_code",
            "bank_name",
            "branch_name",
        ]


class EmiSerializer(serializers.ModelSerializer):
    class Meta:
        model = EMI
        fields = "__all__"
        read_only_fields = ["monthly_emi", "user", "end_date"]

    def create(self, validated_data):
        loan_amount = validated_data["loan_amount"]
        interest_rate = validated_data["interest_rate"]
        tenure = validated_data["tenure_months"]
        start_date = validated_data["start_date"]  # already a date ✔

        # Calculate end_date (Add 30 days per month)
        end_date = start_date + timedelta(days=tenure * 30)
        validated_data["end_date"] = end_date  # 👈 FIX: do NOT use .date()

        # EMI CALCULATION
        monthly_rate = interest_rate / 12 / 100
        emi = (loan_amount * monthly_rate * (1 + monthly_rate) ** tenure) / (
            (1 + monthly_rate) ** tenure - 1
        )

        validated_data["monthly_emi"] = round(emi, 2)

        # Attach logged-in user
        validated_data["user"] = self.context["request"].user

        return super().create(validated_data)


class EMIPaymentSerializer(serializers.ModelSerializer):
    class Meta:
        model = EMIPaymentHistory
        fields = "__all__"
        read_only_fields = ["payment_date"]
