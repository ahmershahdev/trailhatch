from django.contrib import admin
from .models import Trip, Revision, Collaborator, Favorite


class ReviewOnlyAdmin(admin.ModelAdmin):
    def has_add_permission(self, request):
        return False

    def has_change_permission(self, request, obj=None):
        return False

    def has_delete_permission(self, request, obj=None):
        return False


@admin.register(Trip)
class TripAdmin(ReviewOnlyAdmin):
    list_display = ('title', 'destination', 'owner', 'start', 'end', 'updated')
    list_filter = ('destination', 'start')
    search_fields = ('title', 'owner__username')
    exclude = ('share_token',)


@admin.register(Revision)
class RevisionAdmin(ReviewOnlyAdmin):
    list_display = ('trip', 'version', 'created')


@admin.register(Collaborator)
class CollaboratorAdmin(ReviewOnlyAdmin):
    list_display = ('trip', 'user', 'can_edit')


@admin.register(Favorite)
class FavoriteAdmin(ReviewOnlyAdmin):
    list_display = ('user', 'destination')


admin.site.site_header = 'Trailhatch operations'
admin.site.site_title = 'Trailhatch operations'
