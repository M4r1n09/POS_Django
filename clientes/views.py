from django.shortcuts import render

# Create your views here.
def clintes_view(request):
    return render(request, 'clintes.html')