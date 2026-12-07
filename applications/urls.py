
from django.urls import path
from . import views

urlpatterns = [

    path(
        '',
        views.application_list,
        name='application_list'
    ),

    path(
        'add/',
        views.application_create,
        name='application_create'
    ),

    path(
        'edit/<int:pk>/',
        views.application_update,
        name='application_update'
    ),

    path(
        'delete/<int:pk>/',
        views.application_delete,
        name='application_delete'
    ),


    path(
        'follow-ups/',
        views.followup_list,
        name='followup_list'
    ),

    path(
        'follow-ups/add/',
        views.followup_create,
        name='followup_create'
    ),

    path(
        'follow-ups/edit/<int:pk>/',
        views.followup_update,
        name='followup_update'
    ),

    path(
        'follow-ups/delete/<int:pk>/',
        views.followup_delete,
        name='followup_delete'
    ),

    path(
        'follow-ups/complete/<int:pk>/',
        views.followup_complete,
        name='followup_complete'
    ),

]
