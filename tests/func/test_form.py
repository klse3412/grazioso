import json

from wagtail.contrib.forms.models import FormSubmission

from tests.helpers import BakeryTestCase, content, norm, words

URL = '/contact-us/'
VALID = dict(subject='Delivery', your_name='Lee', your_email='lee@example.org',
             purpose='Question', body='Can I collect the bread tomorrow?')
INVALID = [(name + ' empty', {name: ''}) for name in VALID] + [
    ('invalid email', {'your_email': 'invalid'}), ('invalid purpose', {'purpose': 'Other'}),
]


class FormTests(BakeryTestCase):
    expected_name = 'form'

    def submit(self, **changes):
        response = self.client.post(URL, dict(VALID, **changes), follow=True)
        main = self.soup(response).main
        return [response.status_code, bool(main.form), content(main)]

    # 기능: 문의 화면에 폼 항목과 필수 표시가 보인다 · F-FORM-001 · T-FORM-001-FUNC-001
    def test_fields(self):
        form = self.get_soup(URL).main.form
        fields = []
        for label in form.find_all('label'):
            field = form.find(id=label['for'])
            fields.append([norm(label.text), field.get('type', field.name), field.has_attr('required'),
                           '*' in label.parent.get_text(), words(field, 'option')])
        self.observe('F-FORM-001', URL, [form['action'], form['method'].lower(), fields])

    # 기능: 문의를 보내면 감사 화면이 뜬다 · F-FORM-002 · T-FORM-002-FUNC-001
    def test_thanks(self):
        self.observe('F-FORM-002', 'complete', self.submit())

    # 기능: 필수 항목을 비우면 오류가 보이고 감사 화면으로 가지 않는다 · F-FORM-003 · T-FORM-003-FUNC-001
    def test_invalid_submission(self):
        # Legacy server only displays the subject error. Keep email feedback as rendered.
        for case, changes in INVALID:
            self.observe('F-FORM-003', case, self.submit(**changes))

    # 기능: 보낸 문의가 DB에 저장된다 (화면에 안 보이는 결과) · F-FORM-004 · T-FORM-004-FUNC-001
    def test_stored_values(self):
        for case, changes in [('complete', {})] + INVALID:
            before = set(FormSubmission.objects.values_list('pk', flat=True))
            self.submit(**changes)
            new = FormSubmission.objects.exclude(pk__in=before)
            self.observe('F-FORM-004', case, {
                'delta': FormSubmission.objects.count() - len(before),
                'saved': [[row.page.title, json.loads(row.form_data)] for row in new],
            })
