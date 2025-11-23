from django.urls import path
from .views import (
    SignUp,
    Login,
    AddBankAccount,
    GetBankAccounts,
    UpdateBankAccountView,
    DeleteBankAccountView,
    AddEMI,
    GetEMI,
    UpdateEMI,
    DeleteEMI,
    PayEMI,
    PaymentHistory,
)

urlpatterns = [
    path("register/", SignUp.as_view(), name="register"),
    path("login", Login.as_view(), name="login"),
    path("bank/add", AddBankAccount.as_view(), name="add-bank-account"),
    path("bank/list", GetBankAccounts.as_view(), name="bank-list"),
    path(
        "bank/<int:pk>/update",
        UpdateBankAccountView.as_view(),
        name="bank-update",
    ),
    path(
        "bank/<int:pk>/delete",
        DeleteBankAccountView.as_view(),
        name="bank-delete",
    ),
    path("emi/add", AddEMI.as_view()),
    path("emi/list", GetEMI.as_view()),
    path("emi/update/<int:emi_id>", UpdateEMI.as_view()),
    path("emi/delete/<int:emi_id>", DeleteEMI.as_view()),
    path("emi/pay/<int:emi_id>", PayEMI.as_view()),
    path("emi/history/<int:emi_id>", PaymentHistory.as_view()),
]
