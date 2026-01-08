from django.contrib import admin
from .models import Question, Choice


class ChoiceInline(admin.TabularInline):
    model = Choice
    extra = 3


class QuestionAdmin(admin.ModelAdmin):
    fieldsets = [
        (None, {'fields': ['question_text', 'author']}),
        ('Date information', {'fields': ['pub_date'], 'classes': ['collapse']}),
    ]
    inlines = [ChoiceInline]
    list_display = ['question_text', 'pub_date', 'author', 'was_published_recently']
    list_filter = ['pub_date', 'author']
    search_fields = ['question_text', 'author__username']
    list_per_page = 20


admin.site.register(Question, QuestionAdmin)