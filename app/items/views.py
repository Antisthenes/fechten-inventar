from django.http import HttpResponse


def item_list(request):
    return HttpResponse("TODO")


def item_detail(request, pk):
    return HttpResponse("TODO")


def loan_create(request, pk):
    return HttpResponse("TODO")


def loan_list(request):
    return HttpResponse("TODO")


def loan_return(request, pk):
    return HttpResponse("TODO")
