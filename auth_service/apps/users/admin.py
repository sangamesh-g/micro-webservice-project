from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from .models import User, Role, Permission, BlacklistedToken, RefreshTokenRecord, UserProfile, UserSession


class UserProfileInline(admin.StackedInline):
    """Inline admin for user profiles."""
    model = UserProfile
    can_delete = False
    verbose_name_plural = 'Profile'
    extra = 0
    fieldsets = (
        ('Personal Information', {
            'fields': ('bio', 'date_of_birth', 'gender', 'phone_number', 'avatar')
        }),
        ('Address', {
            'fields': ('address_line1', 'address_line2', 'city', 'state', 'country', 'postal_code')
        }),
        ('Professional', {
            'fields': ('job_title', 'company', 'department', 'website', 'linkedin_url', 'github_url')
        }),
        ('Preferences', {
            'fields': ('timezone', 'language', 'email_notifications', 'sms_notifications', 'profile_visibility')
        }),
    )


@admin.register(User)
class CustomUserAdmin(BaseUserAdmin):
    """Custom user admin with profile inline."""
    inlines = (UserProfileInline,)
    list_display = ('email', 'username', 'full_name', 'is_active', 'is_staff', 'created_at')
    list_filter = ('is_active', 'is_staff', 'created_at', 'roles')
    search_fields = ('email', 'username', 'full_name')
    ordering = ('-created_at',)
    
    fieldsets = (
        (None, {'fields': ('email', 'password')}),
        ('Personal info', {'fields': ('username', 'full_name')}),
        ('Permissions', {'fields': ('is_active', 'is_staff', 'roles')}),
        ('Important dates', {'fields': ('last_login', 'created_at')}),
    )
    
    add_fieldsets = (
        (None, {
            'classes': ('wide',),
            'fields': ('email', 'username', 'full_name', 'password1', 'password2'),
        }),
    )
    
    readonly_fields = ('created_at',)


@admin.register(UserProfile)
class UserProfileAdmin(admin.ModelAdmin):
    """Admin for user profiles."""
    list_display = ('user_email', 'full_name_display', 'job_title', 'company', 'city', 'country', 'created_at')
    list_filter = ('gender', 'profile_visibility', 'timezone', 'country', 'created_at')
    search_fields = ('user__email', 'user__full_name', 'bio', 'job_title', 'company')
    readonly_fields = ('created_at', 'updated_at', 'age')
    
    fieldsets = (
        ('User', {
            'fields': ('user',)
        }),
        ('Personal Information', {
            'fields': ('bio', 'date_of_birth', 'age', 'gender', 'phone_number', 'avatar')
        }),
        ('Address', {
            'fields': ('address_line1', 'address_line2', 'city', 'state', 'country', 'postal_code')
        }),
        ('Professional', {
            'fields': ('job_title', 'company', 'department', 'website', 'linkedin_url', 'github_url')
        }),
        ('Preferences', {
            'fields': ('timezone', 'language', 'email_notifications', 'sms_notifications', 'profile_visibility')
        }),
        ('Metadata', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    
    def user_email(self, obj):
        return obj.user.email
    user_email.short_description = 'Email'
    
    def full_name_display(self, obj):
        return obj.user.full_name
    full_name_display.short_description = 'Full Name'


@admin.register(Role)
class RoleAdmin(admin.ModelAdmin):
    """Admin for roles."""
    list_display = ('name', 'description', 'is_active', 'created_at')
    list_filter = ('is_active', 'created_at')
    search_fields = ('name', 'description')
    filter_horizontal = ('permissions',)


@admin.register(Permission)
class PermissionAdmin(admin.ModelAdmin):
    """Admin for permissions."""
    list_display = ('name', 'description', 'created_at')
    search_fields = ('name', 'description')


@admin.register(BlacklistedToken)
class BlacklistedTokenAdmin(admin.ModelAdmin):
    """Admin for blacklisted tokens."""
    list_display = ('jti_preview', 'created_at')
    search_fields = ('jti',)
    readonly_fields = ('jti', 'created_at')
    
    def jti_preview(self, obj):
        return f"{obj.jti[:8]}..." if obj.jti else ""
    jti_preview.short_description = 'Token JTI'


@admin.register(UserSession)
class UserSessionAdmin(admin.ModelAdmin):
    """Admin for user sessions."""
    list_display = (
        'id_preview',
        'user_email',
        'ip_address',
        'is_active',
        'created_at',
        'last_activity'
    )
    list_filter = ('is_active', 'created_at', 'last_activity')
    search_fields = (
        'user__email',
        'user__username',
        'ip_address'
    )
    readonly_fields = (
        'id',
        'user',
        'refresh_token_jti',
        'created_at',
        'last_activity',
        'expires_at'
    )
    
    fieldsets = (
        ('Session Information', {
            'fields': ('id', 'user', 'is_active', 'refresh_token_jti')
        }),
        ('Network', {
            'fields': ('ip_address',)
        }),
        ('Timestamps', {
            'fields': ('created_at', 'last_activity', 'expires_at')
        }),
    )
    
    def id_preview(self, obj):
        return str(obj.id)[:8]
    id_preview.short_description = 'Session ID'
    
    def user_email(self, obj):
        return obj.user.email
    user_email.short_description = 'User'
    user_email.admin_order_field = 'user__email'
    
    actions = ['deactivate_sessions']
    
    def deactivate_sessions(self, request, queryset):
        """Bulk action to deactivate selected sessions"""
        count = queryset.filter(is_active=True).update(is_active=False)
        self.message_user(request, f"{count} session(s) deactivated successfully.")
    deactivate_sessions.short_description = "Deactivate selected sessions"


@admin.register(RefreshTokenRecord)
class RefreshTokenRecordAdmin(admin.ModelAdmin):
    """Admin for refresh token records."""
    list_display = ('jti_preview', 'user_id', 'is_active', 'created_at')
    list_filter = ('is_active', 'created_at')
    search_fields = ('jti', 'user_id')
    readonly_fields = ('jti', 'created_at')
    
    def jti_preview(self, obj):
        return f"{obj.jti[:8]}..." if obj.jti else ""
    jti_preview.short_description = 'Token JTI'