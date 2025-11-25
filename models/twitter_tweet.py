from sqlalchemy import Column, String, Text, DateTime, Integer, Float
from datetime import datetime
from models.base import BaseModel

class TwitterTweet(BaseModel):
    """Model untuk menyimpan Twitter tweets tentang politik"""
    __tablename__ = "twitter_tweets"
    
    # Tweet Content
    tweet_id = Column(String(100), unique=True, nullable=False, index=True)
    text = Column(Text, nullable=False)
    
    # Author Info
    author_username = Column(String(100), nullable=False, index=True)
    author_name = Column(String(200))
    author_followers = Column(Integer, default=0)
    author_verified = Column(String(10), default='False')
    
    # Engagement Metrics
    likes_count = Column(Integer, default=0)
    retweets_count = Column(Integer, default=0)
    replies_count = Column(Integer, default=0)
    views_count = Column(Integer, default=0)
    
    # Classification
    category = Column(String(100))  # pemilu, partai, kebijakan, dll
    sentiment = Column(String(50))  # positive, negative, neutral
    importance_score = Column(Float, default=0.0)  # 0-1
    is_viral = Column(String(10), default='False')
    
    # Tweet Info
    created_at_tweet = Column(DateTime, nullable=False)
    hashtags = Column(String(500))
    mentions = Column(String(500))
    
    def __repr__(self):
        return f"<TwitterTweet(@{self.author_username}, {self.likes_count} likes)>"
    
    def to_dict(self):
        return {
            'id': self.id,
            'tweet_id': self.tweet_id,
            'text': self.text,
            'author_username': self.author_username,
            'author_name': self.author_name,
            'author_followers': self.author_followers,
            'likes_count': self.likes_count,
            'retweets_count': self.retweets_count,
            'replies_count': self.replies_count,
            'category': self.category,
            'sentiment': self.sentiment,
            'importance_score': self.importance_score,
            'is_viral': self.is_viral,
            'created_at_tweet': self.created_at_tweet.isoformat() if self.created_at_tweet else None,
        }
