from django.contrib.auth.models import User
from .models import Novel, CompetitionResult

def members_context(request):
    """Context processor for member categories"""
    
    # Get all users
    all_users = User.objects.all()
    
    # Get authors (users who have posted novels)
    authors = User.objects.filter(novel__isnull=False).distinct()
    authors_with_novels = []
    for author in authors:
        novels = Novel.objects.filter(uploaded_by=author)
        authors_with_novels.append({
            'user': author,
            'novels': novels
        })
    
    # Get competition winners
    try:
        winners = User.objects.filter(
            competitionregistration__result__position__in=['winner', 'runner_up']
        ).distinct()
    except:
        winners = []
    
    # Get others (users who are not authors or winners)
    author_ids = [author.id for author in authors]
    winner_ids = [winner.id for winner in winners]
    excluded_ids = set(author_ids + winner_ids)
    others = all_users.exclude(id__in=excluded_ids)
    
    return {
        'total_members': all_users,
        'authors_with_novels': authors_with_novels,
        'competition_winners': winners,
        'other_members': others,
        'total_members_count': all_users.count(),
        'authors_count': len(authors_with_novels),
        'winners_count': winners.count() if winners else 0,
        'others_count': others.count(),
    }