from django.contrib import admin
from .models import Story, StoryImage  # (include any other related models)

@admin.register(Story)
class StoryAdmin(admin.ModelAdmin):
    list_display = ('title', 'user', 'is_private', 'created_at')
    list_filter = ('is_private', 'created_at')
    search_fields = ('title', 'user__username')

@admin.register(StoryImage)
class StoryImageAdmin(admin.ModelAdmin):
    list_display = ('story', 'image')
