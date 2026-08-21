from django.test import TestCase
from django.urls import reverse
from django.utils import timezone
from .models import Job


class JobModelTest(TestCase):
    def test_create_job(self):
        job = Job.objects.create(
            company="Test Corp",
            job_title="Software Engineer",
            location="Remote",
            salary="$100,000",
            status="Applied",
            applied_date=timezone.now().date(),
            job_url="https://example.com/job",
            notes="Test note",
        )
        self.assertEqual(job.company, "Test Corp")
        self.assertEqual(job.job_title, "Software Engineer")
        self.assertEqual(job.location, "Remote")
        self.assertEqual(job.salary, "$100,000")
        self.assertEqual(job.status, "Applied")
        self.assertEqual(job.job_url, "https://example.com/job")
        self.assertEqual(job.notes, "Test note")
        self.assertIsNotNone(job.created_at)


class JobViewsTest(TestCase):
    def setUp(self):
        self.job1 = Job.objects.create(
            company="Alpha Inc",
            job_title="Backend Developer",
            location="New York",
            salary="$120,000",
            status="Applied",
            applied_date=timezone.now().date(),
        )
        self.job2 = Job.objects.create(
            company="Beta LLC",
            job_title="Frontend Developer",
            location="San Francisco",
            salary="$110,000",
            status="Interview",
            applied_date=timezone.now().date(),
        )
        self.job3 = Job.objects.create(
            company="Gamma Co",
            job_title="Data Scientist",
            location="Remote",
            salary="$130,000",
            status="Rejected",
            applied_date=timezone.now().date(),
        )

    def test_job_list_get(self):
        response = self.client.get(reverse("job_list"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Alpha Inc")
        self.assertContains(response, "Backend Developer")

    def test_add_job_page_get(self):
        response = self.client.get(reverse("job_create"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Add Job Application")

    def test_create_job_post(self):
        data = {
            "company": "Delta Ltd",
            "job_title": "DevOps Engineer",
            "location": "Austin",
            "salary": "$115,000",
            "status": "Applied",
            "applied_date": timezone.now().date().isoformat(),
            "job_url": "https://delta.com/job",
            "notes": "Created via test",
        }
        response = self.client.post(reverse("job_create"), data)
        self.assertEqual(response.status_code, 302)  # redirect
        self.assertTrue(Job.objects.filter(company="Delta Ltd").exists())

    def test_edit_job_get_and_post(self):
        url = reverse("job_update", args=[self.job1.id])
        # GET
        response = self.client.get(url)
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Alpha Inc")
        # POST update
        data = {
            "company": "Alpha Inc Updated",
            "job_title": "Backend Developer",
            "location": "New York",
            "salary": "$125,000",
            "status": "Interview",
            "applied_date": self.job1.applied_date.isoformat(),
            "job_url": "",
            "notes": "",
        }
        response = self.client.post(url, data)
        self.assertEqual(response.status_code, 302)
        self.job1.refresh_from_db()
        self.assertEqual(self.job1.company, "Alpha Inc Updated")
        self.assertEqual(self.job1.status, "Interview")

    def test_delete_job_get_and_post(self):
        url = reverse("job_delete", args=[self.job1.id])
        # GET confirmation
        response = self.client.get(url)
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Alpha Inc")
        # POST delete
        response = self.client.post(url)
        self.assertEqual(response.status_code, 302)
        self.assertFalse(Job.objects.filter(id=self.job1.id).exists())

    def test_search_by_company(self):
        response = self.client.get(reverse("job_list"), {"q": "Alpha"})
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Alpha Inc")
        self.assertNotContains(response, "Beta LLC")
        self.assertNotContains(response, "Gamma Co")

    def test_search_by_job_title(self):
        response = self.client.get(reverse("job_list"), {"q": "Frontend"})
        self.assertContains(response, "Frontend Developer")
        self.assertNotContains(response, "Backend Developer")

    def test_search_by_location(self):
        response = self.client.get(reverse("job_list"), {"q": "Remote"})
        self.assertContains(response, "Data Scientist")
        self.assertNotContains(response, "Backend Developer")

    def test_status_filter(self):
        response = self.client.get(reverse("job_list"), {"status": "Applied"})
        self.assertContains(response, "Alpha Inc")
        self.assertNotContains(response, "Beta LLC")
        self.assertNotContains(response, "Gamma Co")

    def test_combined_search_and_status(self):
        # Add another Applied job with python in title
        Job.objects.create(
            company="Pythonic Co",
            job_title="Python Developer",
            location="Remote",
            salary="$140,000",
            status="Applied",
            applied_date=timezone.now().date(),
        )
        response = self.client.get(reverse("job_list"), {"q": "Python", "status": "Applied"})
        self.assertContains(response, "Pythonic Co")
        self.assertNotContains(response, "Alpha Inc")  # Alpha Inc is Applied but not matching q
        self.assertNotContains(response, "Beta LLC")

    def test_sorting_newest(self):
        # job3 created last in setUp, so newest should be job3 then job2 then job1
        response = self.client.get(reverse("job_list"), {"sort": "newest"})
        self.assertEqual(response.status_code, 200)
        content = response.content.decode()
        # ensure order: job3 appears before job2 before job1
        self.assertLess(content.find("Gamma Co"), content.find("Beta LLC"))
        self.assertLess(content.find("Beta LLC"), content.find("Alpha Inc"))

    def test_sorting_oldest(self):
        response = self.client.get(reverse("job_list"), {"sort": "oldest"})
        content = response.content.decode()
        self.assertLess(content.find("Alpha Inc"), content.find("Beta LLC"))
        self.assertLess(content.find("Beta LLC"), content.find("Gamma Co"))

    def test_sorting_company(self):
        response = self.client.get(reverse("job_list"), {"sort": "company"})
        content = response.content.decode()
        # alphabetical company: Alpha Inc, Beta LLC, Gamma Co
        self.assertLess(content.find("Alpha Inc"), content.find("Beta LLC"))
        self.assertLess(content.find("Beta LLC"), content.find("Gamma Co"))

    def test_dashboard_statistics(self):
        # Current jobs: Applied=1 (job1), Interview=1 (job2), Rejected=1 (job3), Selected=0, Total=3
        response = self.client.get(reverse("job_list"))
        self.assertContains(response, "Total Applications")
        self.assertContains(response, "3")
        self.assertContains(response, "Applied")
        self.assertContains(response, "1")
        self.assertContains(response, "Interviews")
        self.assertContains(response, "1")
        self.assertContains(response, "Rejected")
        self.assertContains(response, "1")
        self.assertContains(response, "Selected")
        self.assertContains(response, "0")

        # With filters, stats should stay same
        response = self.client.get(reverse("job_list"), {"status": "Applied", "q": "Alpha"})
        self.assertContains(response, "Total Applications")
        self.assertContains(response, "3")
        self.assertContains(response, "Applied")
        self.assertContains(response, "1")