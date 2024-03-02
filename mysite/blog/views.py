from django.contrib.auth.decorators import login_required
from django.contrib.auth.mixins import LoginRequiredMixin, PermissionRequiredMixin
from django.core.paginator import Paginator
from django.http import HttpResponse, HttpResponseNotFound, Http404, HttpResponseRedirect, HttpResponsePermanentRedirect
from django.shortcuts import render, redirect, get_object_or_404
from django.urls import reverse, reverse_lazy
from django.template.loader import render_to_string
from django.views import View
from django.views.generic import TemplateView, ListView, DetailView, FormView, CreateView, UpdateView

from blog.forms import AddPostForm, UploadFileForm
from blog.models import Article, Category, TagPost, UploadFiles
from blog.utils import DataMixin


class BlogHome(DataMixin, ListView):
    template_name = "blog/index.html"
    context_object_name = "posts"
    title_page = "Главная страница"

    def get_queryset(self):
        return Article.published.all().select_related("cat")


@login_required
def about(request):
    contact_list = Article.published.all()
    paginator = Paginator(contact_list, 3)

    page_number = request.GET.get("page")
    page_obj = paginator.get_page(page_number)

    return render(request, "blog/about.html", {"title": "О сайте", "page_obj": page_obj})


class ShowPost(DataMixin, DetailView):
    template_name = "blog/post.html"
    slug_url_kwarg = "post_slug"
    context_object_name = "post"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        return self.get_mixin_context(context, title=context["post"].title)

    def get_object(self, queryset=None):
        return get_object_or_404(Article.published, slug=self.kwargs[self.slug_url_kwarg])


class AddPage(PermissionRequiredMixin, LoginRequiredMixin, DataMixin, CreateView):
    form_class = AddPostForm
    template_name = "blog/addpage.html"
    success_url = reverse_lazy("home")
    title_page = "Добавление статьи"
    permission_required = "blog.add_Article"

    def form_valid(self, form):
        w = form.save(commit=False)
        w.author = self.request.user
        return super().form_valid(form)


class UpdatePage(PermissionRequiredMixin, DataMixin, UpdateView):
    model = Article
    fields = ["title", "content", "photo", "is_published"]
    template_name = "blog/addpage.html"
    success_url = reverse_lazy("home")
    title_page = "Редактирование статьи"
    permission_required = "blog.change_Article"


def contact(request):
    return HttpResponse("Обратная связь")


def login(request):
    return HttpResponse("Логин")


class ArticleCategory(DataMixin, ListView):
    template_name = "blog/index.html"
    context_object_name = "posts"
    allow_empty = False

    def get_queryset(self):
        return Article.published.filter(cat__slug=self.kwargs["cat_slug"]).select_related("cat")

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        cat = context["posts"][0].cat
        return self.get_mixin_context(context, title="Категория " + cat.name,
                                      cat_selected=cat.id)


def page_not_found(request, exception):
    return HttpResponseNotFound("<h1>Страница не найдена</h1>")


class TagPostList(DataMixin, ListView):
    template_name = "blog/index.html"
    context_object_name = "posts"
    allow_empty = False

    def get_context_data(self, *, object_list=None, **kwargs):
        context = super().get_context_data(**kwargs)
        tag = TagPost.objects.get(slug=self.kwargs["tag_slug"])
        return self.get_mixin_context(context, title="Тег: " + tag.tag)

    def get_queryset(self):
        return Article.published.filter(tags__slug=self.kwargs["tag_slug"]).select_related("cat")
