using NUnit.Framework; using OpenQA.Selenium.Chrome;
namespace AutomatedTests { [TestFixture] public class ExampleTest { [Test] public void Example() { using var d=new ChromeDriver(); d.Navigate().GoToUrl("https://example.com"); Assert.Pass(); } } }
