from django.shortcuts import redirect
from django.contrib import messages
from django.contrib.auth.decorators import login_required

def admin_required(function=None):
    """
    Decorator for views that checks that the user is logged in and is an admin,
    redirecting to the login page or dashboard if necessary.
    """
    def decorator(view_func):
        def _wrapped_view(request, *args, **kwargs):
            if not request.user.is_authenticated:
                messages.error(request, "Please log in to access this page.")
                return redirect('login')
            
            if request.user.role != 'admin':
                messages.error(request, "You don't have permission to access the admin area.")
                return redirect('dashboard')
                
            return view_func(request, *args, **kwargs)
        return _wrapped_view
    
    if function:
        return decorator(function)
    return decorator

def agent_required(function=None):
    def decorator(view_func):
        def _wrapped_view(request, *args, **kwargs):
            if not request.user.is_authenticated:
                return redirect('login')
            if request.user.role != 'agent':
                messages.error(request, "Access denied. Agent role required.")
                return redirect('dashboard')
            return view_func(request, *args, **kwargs)
        return _wrapped_view
    
    if function:
        return decorator(function)
    return decorator

def woreda_required(function=None):
    def decorator(view_func):
        def _wrapped_view(request, *args, **kwargs):
            if not request.user.is_authenticated:
                return redirect('login')
            if request.user.role != 'woreda':
                messages.error(request, "Access denied. Woreda role required.")
                return redirect('dashboard')
            return view_func(request, *args, **kwargs)
        return _wrapped_view
    
    if function:
        return decorator(function)
    return decorator

def customer_required(function=None):
    def decorator(view_func):
        def _wrapped_view(request, *args, **kwargs):
            if not request.user.is_authenticated:
                return redirect('login')
            if request.user.role != 'customer':
                messages.error(request, "Access denied. Customer role required.")
                return redirect('dashboard')
            return view_func(request, *args, **kwargs)
        return _wrapped_view
    
    if function:
        return decorator(function)
    return decorator