"""keep.md §7 문의 /contact-us/"""
from django.core import mail

from .support import BakeryTestCase, bg_sizes, model, norm, region, soup, text

URL = "/contact-us/"
VALID = {"subject": "Hello", "your_name": "Kim", "your_email": "kim@example.com",
         "purpose": "Question", "body": "Do you sell rye?"}


def form_view(s):
    form = region(s, "main").find("form")
    fields = []
    for wrap in form.find_all(class_="fieldWrapper"):
        control = wrap.find(["input", "select", "textarea"])
        fields.append({
            "label": text(wrap.find("label")),
            "required_mark": text(wrap.find(class_="required")),
            "help": text(wrap.find(class_="help")),
            "control": control.name if control else None,
            "type": control.get("type") if control else None,
            "name": control.get("name") if control else None,
            "required": control.has_attr("required") if control else None,
            "options": [text(o) for o in control.find_all("option")] if control and control.name == "select" else [],
            "value": control.get("value") if control and control.name == "input" else None,
        })
    return {
        "fields": fields,
        "csrf": form.find("input", attrs={"name": "csrfmiddlewaretoken"}) is not None,
        "submit": [i.get("type") for i in form.find_all("input") if i.get("type") == "submit"],
        "method": (form.get("method") or "").upper(),
        "action": form.get("action"),
    }


def submissions():
    return model("wagtailforms.FormSubmission").objects.order_by("id")


class ContactTests(BakeryTestCase):
    section = "s07_contact"

    def post(self, **changes):
        data = dict(VALID, **changes)
        return self.client.post(URL, {k: v for k, v in data.items() if v is not None})

    # keep.md:120 히어로와 본문 아래 입력란, 필수 *, 도움말, CSRF 토큰, submit 버튼
    def test_s7_01_form_screen(self):
        s = self.soup(URL)
        main = region(s, "main")
        self.expect("s7_01", {"form": form_view(s), "text_above_form": text(main.find("h1").find_parent("div")),
                              "hero": bg_sizes(main)})

    # keep.md:121 입력란 5개 모두 필수, Your Email 은 이메일 형식 검증
    def test_s7_02_five_required_fields(self):
        fields = form_view(self.soup(URL))["fields"]
        bad_email = self.post(your_email="not-an-email")
        self.expect("s7_02", {
            "labels": [f["label"] for f in fields],
            "controls": [[f["control"], f["type"]] for f in fields],
            "bad_email_shows_thanks": "Thanks!" in text(region(soup(bad_email), "main")),
            "bad_email_saved": submissions().count(),
        })

    # keep.md:123 보내면 감사 화면(thank_you_text)
    def test_s7_03_thank_you(self):
        resp = self.post()
        self.expect("s7_03", text(region(soup(resp), "main")))

    # keep.md:124 감사 화면은 리다이렉트 없이 같은 URL 의 POST 응답
    def test_s7_04_thanks_on_same_url(self):
        resp = self.post()
        self.expect("s7_04", {"status": resp.status_code, "redirect": resp.get("Location")})

    # keep.md:126 제출 내용이 저장되고, to_address 가 있으면 메일이 나간다
    def test_s7_05_saved_and_mailed(self):
        before = submissions().count()
        self.post()
        self.expect("s7_05", {"saved_before": before, "saved_after": submissions().count(),
                              "mails": len(mail.outbox)})

    # keep.md:127 보낸 문의 → 메일: 받는 사람, 보내는 사람, 제목, 본문 "라벨: 값"
    def test_s7_06_mail_content(self):
        self.post()
        m = mail.outbox[0]
        self.expect("s7_06", {"to": m.to, "from": m.from_email, "subject": m.subject,
                              "body_lines": [norm(line) for line in m.body.splitlines() if line.strip()]})

    # keep.md:129 보낸 문의 → 저장: 필드 clean_name 을 키로
    def test_s7_07_saved_keys(self):
        self.post()
        saved = submissions().last()
        data = saved.get_data() if hasattr(saved, "get_data") else saved.form_data
        self.expect("s7_07", {k: v for k, v in sorted(dict(data).items()) if k in VALID})

    # ⚠️ 원본 버그 유지 — keep.md:131 검증 실패 시 오류 문구는 subject 필드 것만 보인다
    def test_s7_08_bug_only_subject_errors_shown(self):
        out = {}
        for case, change in {"빈 제목": {"subject": None}, "빈 이름": {"your_name": None},
                             "잘못된 이메일": {"your_email": "x"}, "빈 본문": {"body": None}}.items():
            s = soup(self.post(**change))
            main = region(s, "main")
            out[case] = {"alerts": [text(a) for a in main.find_all(attrs={"role": "alert"})],
                         "form_again": main.find("form") is not None}
        self.expect("s7_08", out)
