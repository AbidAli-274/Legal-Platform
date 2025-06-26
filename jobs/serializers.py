from rest_framework import serializers
from .models import JobDetail, JobLink, JobListingPage, CareerLink
from firms.models import Firm


class FirmSerializer(serializers.ModelSerializer):
    """Serializer for Firm model"""
    class Meta:
        model = Firm
        fields = ['id', 'name', 'domain']


class CareerLinkSerializer(serializers.ModelSerializer):
    """Serializer for CareerLink model"""
    firm = FirmSerializer(read_only=True)
    
    class Meta:
        model = CareerLink
        fields = ['id', 'firm', 'career_page_link', 'status', 'created_at', 'updated_at']


class JobListingPageSerializer(serializers.ModelSerializer):
    """Serializer for JobListingPage model"""
    firm = FirmSerializer(read_only=True)
    career_link = CareerLinkSerializer(read_only=True)
    
    class Meta:
        model = JobListingPage
        fields = ['id', 'firm', 'career_link', 'job_listing_page_link', 'status', 'processing_status', 'created_at', 'updated_at']


class JobLinkSerializer(serializers.ModelSerializer):
    """Serializer for JobLink model"""
    firm = FirmSerializer(read_only=True)
    job_listing_page = JobListingPageSerializer(read_only=True)
    
    class Meta:
        model = JobLink
        fields = ['id', 'firm', 'job_listing_page', 'job_url', 'job_container', 'status', 'created_at', 'updated_at']


class JobDetailSerializer(serializers.ModelSerializer):
    """Serializer for JobDetail model"""
    firm = FirmSerializer(read_only=True)
    job_link = JobLinkSerializer(read_only=True)
    
    class Meta:
        model = JobDetail
        fields = [
            'id', 'firm', 'job_link', 'job_url', 'seniority_level', 
            'practice_area', 'city', 'detail', 'status', 'message', 
            'openai_result', 'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']


class JobDetailListSerializer(serializers.ModelSerializer):
    """Simplified serializer for listing job details"""
    firm_name = serializers.CharField(source='firm.name', read_only=True)
    firm_domain = serializers.CharField(source='firm.domain', read_only=True)
    
    class Meta:
        model = JobDetail
        fields = [
            'id', 'firm_name', 'firm_domain', 'job_url', 'seniority_level', 
            'practice_area', 'city', 'status', 'message', 'created_at'
        ]
        read_only_fields = ['id', 'created_at'] 