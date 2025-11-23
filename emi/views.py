from rest_framework import generics, status, permissions
from rest_framework.response import Response
from .serializers import (
    RegisterSerializer,
    LoginSerializer,
    UserSerializer,
    get_tokens_for_user,
)

from rest_framework.views import APIView
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework import status
from .serializers import (
    BankAccountCreateSerializer,
    BankAccountSerializer,
    EmiSerializer,
    EMIPaymentSerializer,
)
from .models import Bankdetails, EMI, EMIPaymentHistory
from django.shortcuts import get_object_or_404
from datetime import datetime, timedelta


class SignUp(generics.CreateAPIView):
    serializer_class = RegisterSerializer
    permission_classes = [permissions.AllowAny]

    def post(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.save()
        tokens = get_tokens_for_user(user)
        return Response(
            {"user": UserSerializer(user).data, "tokens": tokens},
            status=status.HTTP_201_CREATED,
        )


class Login(generics.GenericAPIView):
    serializer_class = LoginSerializer
    permission_classes = [permissions.AllowAny]

    def post(self, request, *args, **kwargs):
        serializer = self.get_serializer(
            data=request.data, context={"request": request}
        )
        serializer.is_valid(raise_exception=True)
        user = serializer.validated_data["user"]
        tokens = get_tokens_for_user(user)
        return Response(
            {"user": UserSerializer(user).data, "tokens": tokens},
            status=status.HTTP_200_OK,
        )


class AddBankAccount(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        serializer = BankAccountCreateSerializer(
            data=request.data, context={"request": request}
        )
        if serializer.is_valid():
            bank = serializer.save()
            return Response({"message": "Bank account added", "bank_id": bank.id})
        return Response(serializer.errors, status=400)


class GetBankAccounts(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        user = request.user
        bank_accounts = Bankdetails.objects.filter(user=user)
        serializer = BankAccountSerializer(bank_accounts, many=True)
        return Response(
            {
                "status": True,
                "message": "Bank accounts fetched successfully",
                "data": serializer.data,
            }
        )


class UpdateBankAccountView(APIView):
    permission_classes = [IsAuthenticated]

    def put(self, request, pk):
        user = request.user
        bank_account = get_object_or_404(Bankdetails, id=pk, user=user)

        serializer = BankAccountSerializer(
            bank_account, data=request.data, partial=True
        )
        if serializer.is_valid():
            serializer.save()
            return Response(
                {
                    "status": True,
                    "message": "Bank account updated successfully",
                    "data": serializer.data,
                }
            )
        return Response({"status": False, "errors": serializer.errors}, status=400)


class DeleteBankAccountView(APIView):
    permission_classes = [IsAuthenticated]

    def delete(self, request, pk):
        user = request.user
        bank_account = get_object_or_404(Bankdetails, id=pk, user=user)

        bank_account.delete()
        return Response(
            {"status": True, "message": "Bank account deleted successfully"}
        )


class AddEMI(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        serializer = EmiSerializer(data=request.data, context={"request": request})
        serializer.is_valid(raise_exception=True)
        emi = serializer.save()

        return Response(
            {"message": "EMI added successfully", "data": EmiSerializer(emi).data}
        )


# LIST EMI
class GetEMI(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        emi = EMI.objects.filter(user=request.user)
        serializer = EmiSerializer(emi, many=True)
        return Response(serializer.data)


# UPDATE EMI
class UpdateEMI(APIView):
    permission_classes = [IsAuthenticated]

    def put(self, request, emi_id):
        try:
            emi = EMI.objects.get(id=emi_id, user=request.user)
        except EMI.DoesNotExist:
            return Response({"error": "EMI not found"}, status=404)

        serializer = EmiSerializer(emi, data=request.data, partial=True)
        if serializer.is_valid():
            serializer.save()
            return Response({"message": "EMI updated", "data": serializer.data})
        return Response(serializer.errors, status=400)


# DELETE EMI
class DeleteEMI(APIView):
    permission_classes = [IsAuthenticated]

    def delete(self, request, emi_id):
        try:
            emi = EMI.objects.get(id=emi_id, user=request.user)
        except EMI.DoesNotExist:
            return Response({"error": "EMI not found"}, status=404)

        emi.delete()
        return Response({"message": "EMI deleted"})


# PAY EMI
class PayEMI(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request, emi_id):
        try:
            emi = EMI.objects.get(id=emi_id, user=request.user)
        except EMI.DoesNotExist:
            return Response({"error": "EMI not found"}, status=404)

        payment = EMIPaymentHistory.objects.create(emi=emi, paid_amount=emi.monthly_emi)

        serializer = EMIPaymentSerializer(payment)
        return Response({"message": "EMI Paid", "data": serializer.data})


# PAYMENT HISTORY
class PaymentHistory(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request, emi_id):
        history = EMIPaymentHistory.objects.filter(emi_id=emi_id)
        serializer = EMIPaymentSerializer(history, many=True)
        return Response(serializer.data)


def calculate_monthly_emi(amount, interest_rate, months):
    r = (interest_rate / 12) / 100
    emi = amount * r * (1 + r) ** months / ((1 + r) ** months - 1)
    return round(emi, 2)


def calculate_end_date(start_date, months):
    return start_date + timedelta(days=30 * months)
