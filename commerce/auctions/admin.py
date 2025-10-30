from django.contrib import admin
from .models import User, Listing, Bid, Comment

# Register your models here.
@admin.register(Listing)
class ListingAdmin(admin.ModelAdmin):
    list_display = ("title", "category", "starting_bid", "active", "user")
    list_filter = ("active", "category")
    search_fields = ("title", "description", "user__username")

@admin.register(Bid)
class BidAdmin(admin.ModelAdmin):
    list_display = ("listing", "user", "bid_amount")

@admin.register(Comment)
class CommentAdmin(admin.ModelAdmin):
    list_display = ("listing", "user", "comment")




