from django.contrib.auth.models import AbstractUser, User
from django.db import models


class User(AbstractUser):
    pass

CATEGORIES = [
    ('Electronics', 'Electronics'),
    ('Decoration', 'Decoration'),
    ('Fashion', 'Fashion'),
    ('Jewelry', 'Jewelry'),
    ('Toys', 'Toys'),
    ('Home', 'Home'),
    ('Books', 'Books'),
    ('Clothes', 'Clothes'),
    ('Other', 'Other')
]


class Listing(models.Model):
    title = models.CharField(max_length=64)
    description = models.TextField()
    starting_bid = models.IntegerField()
    image_url = models.URLField(blank=True, null=True)
    category = models.CharField(max_length=64, choices=CATEGORIES, blank=True, null=True)
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="listings")
    active = models.BooleanField(default=True)
    watchers = models.ManyToManyField(User, blank=True, related_name="watchlist")
    winner = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name="won_auctions")

    def __str__(self):
        return f"{self.title} (${self.starting_bid})"
    

class Bid(models.Model):
    listing = models.ForeignKey(Listing, on_delete=models.CASCADE, related_name="bids")
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="user_bids")
    bid_amount = models.DecimalField(max_digits=10, decimal_places=2)


class Comment(models.Model):
    listing = models.ForeignKey(Listing, on_delete=models.CASCADE, related_name="comments")
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="user_comments")
    comment = models.TextField()

    def __str__(self):
        return f"{self.user.username} on {self.listing.title}"



