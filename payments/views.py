from django.shortcuts import render, redirect, get_object_or_404
from django.urls import reverse
from django.contrib.auth.decorators import login_required
from django.views.decorators.csrf import csrf_exempt
from django.conf import settings
from django.db.models import Sum, Count
from accounts.models import CustomUser, Programme
from django.utils import timezone
from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
import uuid
from .models import Due, Payment
from .forms import PaymentForm
from .paystack import initialize_payment
from .paystack import verify_payment as verify_paystack_payment 
from django.views.generic import CreateView, UpdateView, DeleteView
from django.urls import reverse_lazy
from django.contrib import messages



@login_required
def payment_page(request):
    """
    Handle student payment page with Paystack integration
    """
    # Verify user is a student
    if request.user.role != 'student':
        messages.warning(request, "Only students can make payments")
        return redirect('accounts:logout')
    
    # Get active dues for the student's department
    active_dues = Due.objects.filter(
        department=request.user.department,
        is_active=True
    )
    
    if not active_dues.exists():
        messages.info(request, "No active dues found for your department")
        return redirect('payments:payment_history')
    
    if request.method == 'POST':
        form = PaymentForm(request.POST, dues=active_dues)
        if form.is_valid():
            due = form.cleaned_data['due']
            
            # Verify the due belongs to the student's department
            if due.department != request.user.department:
                messages.error(request, "Invalid due selected")
                return redirect('payments:payment_page')
            
            # Check if payment already exists
            existing_payment = Payment.objects.filter(
                student=request.user,
                due=due,
                status='completed'
            ).first()
            
            if existing_payment:
                messages.warning(request, f"You've already paid for {due.academic_year}")
                return redirect('payments:payment_history')
            
            # Generate unique reference
            reference = str(uuid.uuid4())
            
            # Create payment record
            payment = Payment.objects.create(
                student=request.user,
                due=due,
                amount_paid=due.amount,
                transaction_reference=reference,
                status='pending'
            )
            
            # Initialize Paystack payment
            callback_url = request.build_absolute_uri(
                reverse('payments:verify_payment', args=[reference])
            )
            
            response = initialize_payment(
                email=request.user.email,
                amount=due.amount,
                reference=reference,
                callback_url=callback_url
            )
            
            if response.get('status'):
                return redirect(response['data']['authorization_url'])
            
            messages.error(request, "Failed to initialize payment. Please try again.")
            payment.delete()  # Remove the failed payment record
            return redirect('payments:payment_page')
    else:
        form = PaymentForm(dues=active_dues)
    
    context = {
        'form': form,
        'paystack_public_key': settings.PAYSTACK_PUBLIC_KEY,
    }
    return render(request, 'payments/payment_page.html', context)


@csrf_exempt
def verify_payment(request, reference):
    """
    Verify Paystack payment and update payment record
    """
    payment = get_object_or_404(Payment, transaction_reference=reference)
    
    if payment.status == 'completed':
        messages.info(request, "Payment already verified")
        return redirect('payments:payment_history')
    
    # Verify payment with Paystack
    response = verify_paystack_payment(reference)
    
    if not response.get('status'):
        messages.error(request, "Could not verify payment with Paystack")
        return redirect('payments:payment_history')
    
    if not response.get('data'):
        messages.error(request, "Invalid response from Paystack")
        return redirect('payments:payment_history')
    
    status = response['data'].get('status')
    
    if status == 'success':
        payment.status = 'completed'
        payment.verified = True
        
        # Safely get receipt_url if it exists
        receipt_url = response['data'].get('receipt_url')
        if receipt_url:
            payment.receipt_url = receipt_url
        
        payment.save()
        
        # Send email receipt
        send_payment_receipt(payment)
        
        messages.success(request, "Payment verified successfully!")
    else:
        payment.status = 'failed'
        payment.save()
        messages.error(request, f"Payment verification failed. Status: {status}")
    
    return redirect('payments:payment_history')


def send_payment_receipt(payment):
    """
    Send payment receipt email to student
    """
    # Implement your email sending logic here
    pass


@login_required
def payment_history(request):
    payments = Payment.objects.filter(student=request.user).order_by('-payment_date')
    return render(request, 'payments/payment_history.html', {'payments': payments})





from django.db.models import Q

@login_required
def dashboard(request):
    if request.user.role not in ['hod', 'treasurer']:
        return redirect('accounts:logout')
    
    department = request.user.department
    
    # Get all filter parameters
    academic_year = request.GET.get('year')
    programme_id = request.GET.get('programme')
    student_id = request.GET.get('student_id')
    
    # Base queryset
    payments = Payment.objects.filter(
        student__department=department
    ).select_related(
        'student', 'due'
    ).prefetch_related(
        'student__programme'
    )
    
    # Apply filters
    if academic_year:
        payments = payments.filter(due__academic_year=academic_year)
    if programme_id:
        payments = payments.filter(student__programme_id=programme_id)
    if student_id:
        payments = payments.filter(
            Q(student__student_id__icontains=student_id) |
            Q(student__last_name__icontains=student_id) |
            Q(student__first_name__icontains=student_id)
        )
    
    # Calculate statistics
    stats = payments.aggregate(
        total=Count('id'),
        completed=Count('id', filter=Q(status='completed')),
        pending=Count('id', filter=Q(status='pending')),
        amount=Sum('amount_paid')
    )
    
    # Get filter options
    years = Due.objects.filter(
        department=department,
        payment__isnull=False
    ).values_list('academic_year', flat=True).distinct().order_by('-academic_year')
    
    programmes = Programme.objects.filter(
        department=department
    ).order_by('name')
    
    # Get recent payments
    recent_payments = payments.order_by('-payment_date')[:10]
    
    context = {
        'total_payments': stats['total'],
        'total_amount': stats['amount'] or 0,
        'completed_payments': stats['completed'],
        'pending_payments': stats['pending'],
        'recent_payments': recent_payments,
        'years': years,
        'programmes': programmes,
        'selected_year': academic_year,
        'selected_programme': programme_id,
        'student_id_query': student_id or '',
    }
    return render(request, 'payments/dashboard.html', context)




class DueCreateView(LoginRequiredMixin, UserPassesTestMixin, CreateView):
    model = Due
    fields = ['academic_year', 'amount', 'description', 'due_date', 'is_active']
    template_name = 'payments/due_form.html'
    success_url = reverse_lazy('payments:dues_list')

    def test_func(self):
        return self.request.user.role in ['hod', 'admin']
    
    def form_valid(self, form):
        form.instance.department = self.request.user.department
        messages.success(self.request, 'Due created successfully!')
        return super().form_valid(form)

class DueUpdateView(LoginRequiredMixin, UserPassesTestMixin, UpdateView):
    model = Due
    fields = ['academic_year', 'amount', 'description', 'due_date', 'is_active']
    template_name = 'payments/due_form.html'
    success_url = reverse_lazy('payments:dues_list')

    def test_func(self):
        due = self.get_object()
        return self.request.user.role in ['hod', 'admin'] and due.department == self.request.user.department

class DueDeleteView(LoginRequiredMixin, UserPassesTestMixin, DeleteView):
    model = Due
    template_name = 'payments/due_confirm_delete.html'
    success_url = reverse_lazy('payments:dues_list')

    def test_func(self):
        due = self.get_object()
        return self.request.user.role in ['hod', 'admin'] and due.department == self.request.user.department
    
    def delete(self, request, *args, **kwargs):
        messages.success(request, 'Due deleted successfully!')
        return super().delete(request, *args, **kwargs)

@login_required
def dues_list(request):
    if request.user.role not in ['hod', 'admin']:
        return redirect('home')
    
    dues = Due.objects.filter(
        department=request.user.department
    ).order_by('-academic_year', '-due_date')
    
    context = {
        'dues': dues,
        'current_year': timezone.now().year
    }
    return render(request, 'payments/dues_list.html', context)