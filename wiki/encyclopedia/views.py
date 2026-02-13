from django.shortcuts import render, redirect
from django.http import HttpResponse

import markdown2
import random
from . import util


def index(request):
    return render(request, "encyclopedia/index.html", {
        "entries": util.list_entries()
    })


def entry(request, title):
    content = util.get_entry(title)
    if content is None:
        return render(request, "encyclopedia/error.html", {
            "message": f"No results found for wanted page: '{title}'"
        })
    
    contenter = markdown2.markdown(content)
    return render(request, "encyclopedia/entry.html", {
        "title": title,
        "content": contenter
    })


def search(request):
    want = request.GET.get('q', '')
    if not want:
        return redirect('index')
    
    entries = util.list_entries()
    exact_match = None
    substring_matches = []
    
    for entry in entries:
        if entry.lower() == want.lower():
            exact_match = entry
            break
        elif want.lower() in entry.lower():
            substring_matches.append(entry)
    
    if exact_match:
        return redirect('entry', title=exact_match)
    else:
        return render(request, "encyclopedia/search.html", {
            "want": want,
            "results": substring_matches
        })


def new_page(request):
    if request.method == "POST":
        title = request.POST.get("title")
        content = request.POST.get("content")
        
        if not title or not content:
            return render(request, "encyclopedia/error.html", {
                "message": f"Both {title} and {content} are required"
            })
        
        if util.get_entry(title):
            return render(request, "encyclopedia/error.html", {
                "message": f"An entry with title '{title}' already exists."
            })
        
        util.save_entry(title, content)
        return redirect('entry', title=title)
    
    return render(request, "encyclopedia/new.html")


def edit_page(request, title):
    if request.method == "POST":
        content = request.POST.get("content")
        util.save_entry(title, content)
        return redirect('entry', title=title)
    
    content = util.get_entry(title)
    if content is None:
        return render(request, "encyclopedia/error.html", {
            "message": f"The page '{title}' was not found."
        })
    
    return render(request, "encyclopedia/edit.html", {
        "title": title,
        "content": content
    })


def random_page(request):
    entries = util.list_entries()
    if not entries:
        return render(request, "encyclopedia/error.html", {
            "message": "No entries found."
        })
    
    random_title = random.choice(entries)
    return redirect('entry', title=random_title)


