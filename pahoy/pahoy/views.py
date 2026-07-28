from django.http import JsonResponse


def api_root(request):
    return JsonResponse({
        "service": "PaHoy API",
        "version": "1.0.0",
        "endpoints": {
            "auth": "/api/auth/",
            "profile": "/api/profile/",
            "skills": "/api/skills/",
            "gigs": "/api/gigs/",
            "contracts": "/api/contracts/",
            "reviews": "/api/reviews/",
            "talents": "/api/talents/",
            "chat": "/api/chat/",
        }
    })
