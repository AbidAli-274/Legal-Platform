from rest_framework import serializers
from firms.models import Firm


class FirmListSerializer(serializers.ModelSerializer):
    """Serializer for listing firms with basic information"""
    job_listing_progress = serializers.SerializerMethodField()
    
    class Meta:
        model = Firm
        fields = [
            "id", 
            "name", 
            "domain", 
            "status", 
            "created_at", 
            "updated_at",
            "job_listing_progress"
        ]
    
    def get_job_listing_progress(self, obj):
        """Get job listing processing progress for the firm"""
        total, processed, completed = obj.get_job_listing_progress()
        return {
            "total_links": total,
            "processed_links": processed,
            "completed_links": completed,
            "progress_percentage": (processed / total * 100) if total > 0 else 0
        }


class FirmSerializer(serializers.ModelSerializer):
    """Detailed serializer for firm with all fields"""
    job_listing_progress = serializers.SerializerMethodField()
    sources_count = serializers.SerializerMethodField()
    cookie_banner_records_count = serializers.SerializerMethodField()
    
    class Meta:
        model = Firm
        fields = [
            "id", 
            "name", 
            "domain", 
            "status", 
            "created_at", 
            "updated_at",
            "job_listing_progress",
            "sources_count",
            "cookie_banner_records_count"
        ]
    
    def get_job_listing_progress(self, obj):
        """Get job listing processing progress for the firm"""
        total, processed, completed = obj.get_job_listing_progress()
        return {
            "total_links": total,
            "processed_links": processed,
            "completed_links": completed,
            "progress_percentage": (processed / total * 100) if total > 0 else 0
        }
    
    def get_sources_count(self, obj):
        """Get count of sources for this firm"""
        return obj.sources.count()
    
    def get_cookie_banner_records_count(self, obj):
        """Get count of cookie banner records for this firm"""
        return obj.cookie_banner_records.count() 