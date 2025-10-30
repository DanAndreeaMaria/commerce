from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.db import IntegrityError
from django.http import HttpResponse, HttpResponseRedirect
from django.shortcuts import render, redirect, get_object_or_404
from django.urls import reverse
from django.contrib import messages

from .models import User, Listing, Bid, Comment, CATEGORIES
from decimal import Decimal


def index(request):
    active_listings = Listing.objects.filter(active=True)
    return render(request, "auctions/index.html", {
        "listings": active_listings
    })


def login_view(request):
    if request.method == "POST":

        # Attempt to sign user in
        username = request.POST["username"]
        password = request.POST["password"]
        user = authenticate(request, username=username, password=password)

        # Check if authentication successful
        if user is not None:
            login(request, user)
            return HttpResponseRedirect(reverse("index"))
        else:
            return render(request, "auctions/login.html", {
                "message": "Invalid username and/or password."
            })
    else:
        return render(request, "auctions/login.html")


def logout_view(request):
    logout(request)
    return HttpResponseRedirect(reverse("index"))


def register(request):
    if request.method == "POST":
        username = request.POST["username"]
        email = request.POST["email"]

        # Ensure password matches confirmation
        password = request.POST["password"]
        confirmation = request.POST["confirmation"]
        if password != confirmation:
            return render(request, "auctions/register.html", {
                "message": "Passwords must match."
            })

        # Attempt to create new user
        try:
            user = User.objects.create_user(username, email, password)
            user.save()
        except IntegrityError:
            return render(request, "auctions/register.html", {
                "message": "Username already taken."
            })
        login(request, user)
        return HttpResponseRedirect(reverse("index"))
    else:
        return render(request, "auctions/register.html")
    
@login_required
def create_listing(request):
        # if not request.user.is_authenticated:
        #     return HttpResponseRedirect(reverse("login"))
        
        if request.method == "GET":
            return render(request, "auctions/create_listing.html")

        if request.method == "POST":  
            title = request.POST["title"] 
            description = request.POST["description"]
            starting_bid = request.POST["starting_bid"]
            image_url = request.POST.get("image_url")
            category = request.POST.get("category")

            listing = Listing(
                title=title,
                description=description,
                starting_bid=starting_bid,
                image_url=image_url,
                category=category,
                user=request.user
            )
            listing.save()

            return HttpResponseRedirect(reverse("index"))
        

def listing_page(request, listing_id):
    listing = Listing.objects.get(id=listing_id)

    # Get the current highest bid
    current_bid = listing.bids.order_by("-bid_amount").first()

    if request.method == "POST" and request.user.is_authenticated:
        text = request.POST.get("comment_text")
        if text:
            Comment.objects.create(listing=listing, user=request.user, comment=text)
        return redirect("listing_page", listing_id=listing_id)

    context = {
        "listing": listing,
        "current_bid": current_bid
    }
    return render(request, "auctions/listing_page.html", context)
        

# Adds or removes listing items
@login_required
def toggle_watchlist(request, listing_id):
    # if not request.user.is_authenticated:
    #     return redirect("login")
    
    listing = Listing.objects.get(id=listing_id)

    if request.user in listing.watchers.all():
        listing.watchers.remove(request.user) # Remove from watchlist
    else:
        listing.watchers.add(request.user) # Add to watchlist

    return redirect("listing_page", listing_id=listing_id)
    

# Show the current user;s watchlist
@login_required
def watchlist_view(request):
    # if not request.user.is_authenticated:
    #     return redirect("login")
    
    listings = request.user.watchlist.all()
    
    return render(request, "auctions/watchlist.html", {
        "listings": listings
    })


@login_required
def place_bid(request, listing_id):
    # if not request.user.is_authenticated:
    #     return redirect("login")
    
    listing = Listing.objects.get(id=listing_id)

    try:
        bid_amount = Decimal(request.POST.get("bid_amount", 0))
    except:
        messages.error(request, "Enter a valid number for your bid.")
        return redirect("listing_page", listing_id=listing_id)

    # Get the highest current bid
    current_highest_bid = listing.bids.order_by("-bid_amount").first()
    min_valid_bid = listing.starting_bid
    if current_highest_bid:
        min_valid_bid = current_highest_bid.bid_amount

    # Validate the bid
    if bid_amount > min_valid_bid:
        Bid.objects.create(listing=listing, user=request.user, bid_amount=bid_amount)
    else:
        messages.error(request, f"Your bid must be higher than ${min_valid_bid}")
    
    return redirect("listing_page", listing_id=listing_id)


@login_required
def close_auction(request, listing_id):
    listing = get_object_or_404(Listing, pk=listing_id)

    # Check if user is the owner
    if request.user != listing.user:
        messages.error(request, "You are not allowed to close this auction!")
        return redirect("listing_page", listing_id=listing_id)
    
    # Find the highest bid
    highest_bid = listing.bids.order_by('-bid_amount').first() if hasattr(listing, 'bids') else None

    # Set the winner, if there is one
    if highest_bid:
        listing.winner = highest_bid.user

    listing.active = False
    listing.save()

    messages.success(request, "Auction closed successfully!")
    return redirect("listing_page", listing_id=listing_id)


def categories_view(request):
    return render(request, "auctions/categories.html", {
        "categories": [category[0] for category in CATEGORIES]
    })


def category_listings(request, category_name):
    listings = Listing.objects.filter(category=category_name, active=True)
    return render(request, "auctions/category_listings.html", {
        "category": category_name,
        "listings": listings
    })
    
