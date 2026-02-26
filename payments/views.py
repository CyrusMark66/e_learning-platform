import requests
from django.shortcuts import render, get_object_or_404, redirect
from django.conf import settings
from django.contrib.auth.decorators import login_required
from django.core.mail import send_mail
from courses.models import Course, Enrollment
from .models import Payment



@login_required
def initiate_payment(request, course_id):
    # Get the selected course
    course = get_object_or_404(Course, id=course_id)

    # Paystack expects the amount in kobo (1 KES = 100 kobo)
    amount = int(course.price * 100)

    # Ensure the user has an email (Paystack requires it)
    email = request.user.email
    if not email:
        return render(request, "payments/payment_error.html", {
            "error": "You must have an email address to make a payment."
        })

    # Set request headers
    headers = {
        "Authorization": f"Bearer {settings.PAYSTACK_SECRET_KEY}",
        "Content-Type": "application/json",
    }

    # Prepare Paystack initialization data
    data = {
        "email": email,
        "amount": amount,
        "callback_url": request.build_absolute_uri("/payments/verify/"),
    }

    try:
        response = requests.post(
            "https://api.paystack.co/transaction/initialize",
            json=data,
            headers=headers,
            timeout=10
        )
        res_data = response.json()
    except requests.RequestException:
        return render(request, "payments/payment_error.html", {
            "error": "Network error while connecting to Paystack."
        })

    # Handle Paystack response
    if res_data.get("status"):
        authorization_url = res_data["data"]["authorization_url"]
        reference = res_data["data"]["reference"]

        # Save the payment record before redirecting
        Payment.objects.create(
            student=request.user,
            course=course,
            amount=course.price,
            reference=reference,
            status="pending",
        )

        # Redirect to Paystack payment page
        return redirect(authorization_url)
    else:
        return render(request, "payments/payment_error.html", {
            "error": res_data.get("message", "Payment initialization failed.")
        })
@login_required
def verify_payment(request):
    reference = request.GET.get("reference")
    headers = {"Authorization": f"Bearer {settings.PAYSTACK_SECRET_KEY}"}
    response = requests.get(f"https://api.paystack.co/transaction/verify/{reference}", headers=headers)
    res_data = response.json()

    payment = get_object_or_404(Payment, reference=reference)

    if res_data.get("data", {}).get("status") == "success":
        payment.status = 'success'
        payment.save()

        # ✅ Auto-enroll the student
        enrollment, created = Enrollment.objects.get_or_create(
            student=request.user,
            course=payment.course,
            
        )

        # ✅ Send emails (optional)
        send_mail(
            subject='Payment Successful - Enrollment Confirmed',
            message=f'You have successfully enrolled in {payment.course.title}.',
            from_email=settings.DEFAULT_FROM_EMAIL,
            recipient_list=[request.user.email],
            fail_silently=True,
        )

        send_mail(
            subject='New Student Enrollment',
            message=f'{request.user.username} has enrolled in your course: {payment.course.title}.',
            from_email=settings.DEFAULT_FROM_EMAIL,
            recipient_list=[payment.course.teacher.email],
            fail_silently=True,
        )

        return render(request, "payments/payment_success.html", {"payment": payment})

    else:
        payment.status = 'failed'
        payment.save()
        return render(request, "payments/payment_failed.html", {"payment": payment})
