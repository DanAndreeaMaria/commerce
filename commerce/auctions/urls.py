from django.urls import path

from . import views

urlpatterns = [
    path("", views.index, name="index"),
    path("login", views.login_view, name="login"),
    path("logout", views.logout_view, name="logout"),
    path("register", views.register, name="register"),
    path("create_listing", views.create_listing, name="create_listing"),
    path("listings/<int:listing_id>", views.listing_page, name="listing_page"),
    path("listings/<int:listing_id>/watchlist", views.toggle_watchlist, name="toggle_watchlist"),
    path("watchlist", views.watchlist_view, name="watchlist"),
    path("listings/<int:listing_id>/bid", views.place_bid, name="place_bid"),
    path("listings/<int:listing_id>/close", views.close_auction, name="close_auction"),
    path("categories/", views.categories_view, name="categories"),
    path("categories/<str:category_name>/", views.category_listings, name="category_listings")
    ]
