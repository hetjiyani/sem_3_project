-- phpMyAdmin SQL Dump
-- version 5.2.1
-- https://www.phpmyadmin.net/
--
-- Host: 127.0.0.1
-- Generation Time: Dec 27, 2026 at 12:16 PM
-- Server version: 10.4.32-MariaDB
-- PHP Version: 8.2.12

SET SQL_MODE = "NO_AUTO_VALUE_ON_ZERO";
START TRANSACTION;
SET time_zone = "+00:00";


/*!40101 SET @OLD_CHARACTER_SET_CLIENT=@@CHARACTER_SET_CLIENT */;
/*!40101 SET @OLD_CHARACTER_SET_RESULTS=@@CHARACTER_SET_RESULTS */;
/*!40101 SET @OLD_COLLATION_CONNECTION=@@COLLATION_CONNECTION */;
/*!40101 SET NAMES utf8mb4 */;

--
-- Database: `job360`
--

-- --------------------------------------------------------

--
-- Table structure for table `admin_accounts`
--

CREATE TABLE `admin_accounts` (
  `admin_id` int(11) NOT NULL,
  `email` varchar(255) NOT NULL,
  `password` varchar(255) NOT NULL,
  `full_name` varchar(120) DEFAULT 'Administrator',
  `created_at` timestamp NOT NULL DEFAULT current_timestamp()
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

--
-- Dumping data for table `admin_accounts`
--

INSERT INTO `admin_accounts` (`admin_id`, `email`, `password`, `full_name`, `created_at`) VALUES
(1, 'admin@job360.local', 'admin123', 'Job360 Admin', '2026-12-27 06:04:27');

-- --------------------------------------------------------

--
-- Table structure for table `admin_notifications`
--

CREATE TABLE `admin_notifications` (
  `notif_id` int(11) NOT NULL,
  `user_id` int(11) NOT NULL,
  `title` varchar(180) NOT NULL,
  `message` varchar(1000) NOT NULL,
  `severity` varchar(20) DEFAULT 'info',
  `is_read` tinyint(1) DEFAULT 0,
  `created_at` timestamp NOT NULL DEFAULT current_timestamp()
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

--
-- Dumping data for table `admin_notifications`
--

INSERT INTO `admin_notifications` (`notif_id`, `user_id`, `title`, `message`, `severity`, `is_read`, `created_at`) VALUES
(3, 1, 'information fillup', 'please visit our website and fill your profile details', 'warning', 0, '2026-12-27 06:31:36'),
(4, 1, 'information fillup', 'please visit our website and fill your profile details', 'warning', 0, '2026-12-27 06:41:20');

-- --------------------------------------------------------

--
-- Table structure for table `agent_notifications`
--

CREATE TABLE `agent_notifications` (
  `notification_id` int(11) NOT NULL,
  `user_id` int(11) NOT NULL,
  `rule_id` int(11) DEFAULT NULL,
  `job_id` varchar(50) NOT NULL,
  `job_title` varchar(255) NOT NULL,
  `company_name` varchar(255) DEFAULT '',
  `location` varchar(255) DEFAULT '',
  `category_label` varchar(100) DEFAULT '',
  `job_url` text DEFAULT NULL,
  `posted_text` varchar(100) DEFAULT '',
  `message` varchar(500) NOT NULL,
  `is_read` tinyint(1) DEFAULT 0,
  `created_at` timestamp NOT NULL DEFAULT current_timestamp()
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

--
-- Dumping data for table `agent_notifications`
--

INSERT INTO `agent_notifications` (`notification_id`, `user_id`, `rule_id`, `job_id`, `job_title`, `company_name`, `location`, `category_label`, `job_url`, `posted_text`, `message`, `is_read`, `created_at`) VALUES
(59, 1, 2, '4444262929', 'Software Development Engineer (SDE) Intern - ClockFlex', 'SaaSFlex', 'Greater Ahmedabad Area', 'LinkedIn Live', 'https://in.linkedin.com/jobs/view/software-development-engineer-sde-intern-clockflex-at-saasflex-4444262929?position=1&pageNum=0&refId=z1hIqu0LFqtFlxOmMYQ0eg%3D%3D&trackingId=lh3ylVimCc3Ay4vZvRSyjg%3D%3D', '5 months ago', 'Live LinkedIn opportunity found: Software Development Engineer (SDE) Intern - ClockFlex at SaaSFlex in Greater Ahmedabad Area (search: \'sde intern\').', 0, '2026-12-27 04:34:59'),
(60, 1, 2, '4437871977', 'PHP Developer Intern', 'TMBS HR', 'Ahmedabad, Gujarat, India', 'LinkedIn Live', 'https://in.linkedin.com/jobs/view/php-developer-intern-at-tmbs-hr-4437871977?position=2&pageNum=0&refId=z1hIqu0LFqtFlxOmMYQ0eg%3D%3D&trackingId=VObN%2Fo1ZOnM1bN08Eh1W1A%3D%3D', '5 months ago', 'Live LinkedIn opportunity found: PHP Developer Intern at TMBS HR in Ahmedabad, Gujarat, India (search: \'sde intern\').', 0, '2026-12-27 04:34:59'),
(61, 1, 2, '4437892321', 'App Developer', 'TMBS HR', 'Ahmedabad, Gujarat, India', 'LinkedIn Live', 'https://in.linkedin.com/jobs/view/app-developer-at-tmbs-hr-4437892321?position=3&pageNum=0&refId=z1hIqu0LFqtFlxOmMYQ0eg%3D%3D&trackingId=nfkJjLnDS7V24%2B6IaXo3Ug%3D%3D', '5 months ago', 'Live LinkedIn opportunity found: App Developer at TMBS HR in Ahmedabad, Gujarat, India (search: \'sde intern\').', 0, '2026-12-27 04:34:59'),
(62, 1, 2, '4503480820', 'Mobile App Developer (iOS & Android) Intern', 'Jansoft Global', 'Ahmedabad, Gujarat, India', 'LinkedIn Live', 'https://in.linkedin.com/jobs/view/mobile-app-developer-ios-android-intern-at-jansoft-global-4503480820?position=4&pageNum=0&refId=z1hIqu0LFqtFlxOmMYQ0eg%3D%3D&trackingId=3GD1Vtn9BW19O7iOthy%2FcA%3D%3D', '1 week ago', 'Live LinkedIn opportunity found: Mobile App Developer (iOS & Android) Intern at Jansoft Global in Ahmedabad, Gujarat, India (search: \'sde intern\').', 0, '2026-12-27 04:34:59'),
(63, 1, 2, '4505172457', 'Frontend Developer Intern', 'Kaizenith Technologies', 'Greater Ahmedabad Area', 'LinkedIn Live', 'https://in.linkedin.com/jobs/view/frontend-developer-intern-at-kaizenith-technologies-4505172457?position=5&pageNum=0&refId=z1hIqu0LFqtFlxOmMYQ0eg%3D%3D&trackingId=K67oHQA21UgXs9VSy%2FNlkg%3D%3D', '4 days ago', 'Live LinkedIn opportunity found: Frontend Developer Intern at Kaizenith Technologies in Greater Ahmedabad Area (search: \'sde intern\').', 0, '2026-12-27 04:34:59'),
(64, 1, 2, '4489340992', 'Shopify & WordPress Developer Intern', 'Inspia Technologies', 'Ahmedabad, Gujarat, India', 'LinkedIn Live', 'https://in.linkedin.com/jobs/view/shopify-wordpress-developer-intern-at-inspia-technologies-4489340992?position=6&pageNum=0&refId=z1hIqu0LFqtFlxOmMYQ0eg%3D%3D&trackingId=H%2BKnm7dSsgZ2TfM0O19ugQ%3D%3D', '1 month ago', 'Live LinkedIn opportunity found: Shopify & WordPress Developer Intern at Inspia Technologies in Ahmedabad, Gujarat, India (search: \'sde intern\').', 0, '2026-12-27 04:34:59'),
(65, 1, 2, '4432582470', 'Salesforce Intern (6-Month Internship with Job Opportunity)', 'PeriScan – AI Business Card Scanner', 'Ahmedabad, Gujarat, India', 'LinkedIn Live', 'https://in.linkedin.com/jobs/view/salesforce-intern-6-month-internship-with-job-opportunity-at-periscan-%E2%80%93-ai-business-card-scanner-4432582470?position=7&pageNum=0&refId=z1hIqu0LFqtFlxOmMYQ0eg%3D%3D&trackingId=vaYuUryKV0sXU7LLvvZ%2B9w%3D%3D', '6 months ago', 'Live LinkedIn opportunity found: Salesforce Intern (6-Month Internship with Job Opportunity) at PeriScan – AI Business Card Scanner in Ahmedabad, Gujarat, India (search: \'sde intern\').', 0, '2026-12-27 04:34:59'),
(66, 1, 2, '4504294240', 'Associate Software Engineer', 'TalentRabbit', 'Ahmedabad, Gujarat, India', 'LinkedIn Live', 'https://in.linkedin.com/jobs/view/associate-software-engineer-at-talentrabbit-4504294240?position=8&pageNum=0&refId=z1hIqu0LFqtFlxOmMYQ0eg%3D%3D&trackingId=6EYLWAMP0xy05j6AaXeoOQ%3D%3D', '22 hours ago', 'Live LinkedIn opportunity found: Associate Software Engineer at TalentRabbit in Ahmedabad, Gujarat, India (search: \'sde intern\').', 0, '2026-12-27 04:34:59'),
(67, 1, 2, '4504190490', 'AI & Process Automation Internship in Gandhinagar, Ahmedabad', 'Technik Spirits MedTech Pvt. Ltd.', 'Ahmedabad, Gujarat, India', 'LinkedIn Live', 'https://in.linkedin.com/jobs/view/ai-process-automation-internship-in-gandhinagar-ahmedabad-at-technik-spirits-medtech-pvt-ltd-4504190490?position=9&pageNum=0&refId=z1hIqu0LFqtFlxOmMYQ0eg%3D%3D&trackingId=wXFfW6At19%2FHsjppyaioEw%3D%3D', '1 week ago', 'Live LinkedIn opportunity found: AI & Process Automation Internship in Gandhinagar, Ahmedabad at Technik Spirits MedTech Pvt. Ltd. in Ahmedabad, Gujarat, India (search: \'sde intern\').', 0, '2026-12-27 04:34:59'),
(68, 1, 2, '4405651759', 'Java Developer', 'ConceptServe Technologies', 'Ahmedabad, Gujarat, India', 'LinkedIn Live', 'https://in.linkedin.com/jobs/view/java-developer-at-conceptserve-technologies-4405651759?position=10&pageNum=0&refId=z1hIqu0LFqtFlxOmMYQ0eg%3D%3D&trackingId=lXs0evDRTnnCtuIjNeu7sg%3D%3D', '8 months ago', 'Live LinkedIn opportunity found: Java Developer at ConceptServe Technologies in Ahmedabad, Gujarat, India (search: \'sde intern\').', 0, '2026-12-27 04:34:59'),
(69, 1, 2, '4505500016', 'Backend Developer (Fresher)', 'MailerMen', 'Ahmedabad, Gujarat, India', 'LinkedIn Live', 'https://in.linkedin.com/jobs/view/backend-developer-fresher-at-mailermen-4505500016?position=11&pageNum=0&refId=z1hIqu0LFqtFlxOmMYQ0eg%3D%3D&trackingId=xoVWYxX%2FEryTtF6akQETdQ%3D%3D', '17 hours ago', 'Live LinkedIn opportunity found: Backend Developer (Fresher) at MailerMen in Ahmedabad, Gujarat, India (search: \'sde intern\').', 0, '2026-12-27 04:34:59'),
(70, 1, 2, '4217803475', 'Fresher Php Developer', 'Pixlogix Infotech Pvt. Ltd.', 'Ahmedabad, Gujarat, India', 'LinkedIn Live', 'https://in.linkedin.com/jobs/view/fresher-php-developer-at-pixlogix-infotech-pvt-ltd-4217803475?position=12&pageNum=0&refId=z1hIqu0LFqtFlxOmMYQ0eg%3D%3D&trackingId=e1hYR0lEXuou6yeQvVdxcg%3D%3D', '1 year ago', 'Live LinkedIn opportunity found: Fresher Php Developer at Pixlogix Infotech Pvt. Ltd. in Ahmedabad, Gujarat, India (search: \'sde intern\').', 0, '2026-12-27 04:34:59'),
(71, 1, 2, '4405648878', 'PHP Developer', 'ConceptServe Technologies', 'Ahmedabad, Gujarat, India', 'LinkedIn Live', 'https://in.linkedin.com/jobs/view/php-developer-at-conceptserve-technologies-4405648878?position=13&pageNum=0&refId=z1hIqu0LFqtFlxOmMYQ0eg%3D%3D&trackingId=dCvUrHzr0nW2BVR1HUx8ww%3D%3D', '8 months ago', 'Live LinkedIn opportunity found: PHP Developer at ConceptServe Technologies in Ahmedabad, Gujarat, India (search: \'sde intern\').', 0, '2026-12-27 04:34:59'),
(72, 1, 2, '4443764574', 'Fresher PHP developer', 'Joykal Infotech', 'Ahmedabad, Gujarat, India', 'LinkedIn Live', 'https://in.linkedin.com/jobs/view/fresher-php-developer-at-joykal-infotech-4443764574?position=14&pageNum=0&refId=z1hIqu0LFqtFlxOmMYQ0eg%3D%3D&trackingId=gR9OPbvig4pQTwExqBd1eA%3D%3D', '5 months ago', 'Live LinkedIn opportunity found: Fresher PHP developer at Joykal Infotech in Ahmedabad, Gujarat, India (search: \'sde intern\').', 0, '2026-12-27 04:34:59'),
(81, 1, 2, '4504198239', 'AI & Process Automation Internship in Gandhinagar, Ahmedabad', 'Technik Spirits MedTech Pvt. Ltd.', 'Gandhinagar, Gujarat, India', 'LinkedIn Live', 'https://in.linkedin.com/jobs/view/ai-process-automation-internship-in-gandhinagar-ahmedabad-at-technik-spirits-medtech-pvt-ltd-4504198239?position=7&pageNum=0&refId=aFt%2BjEWn6pJpVZ8WQbiogg%3D%3D&trackingId=%2FdPgsD0I47Iycz2e5ervQg%3D%3D', '1 week ago', 'Live LinkedIn opportunity found: AI & Process Automation Internship in Gandhinagar, Ahmedabad at Technik Spirits MedTech Pvt. Ltd. in Gandhinagar, Gujarat, India (search: \'sde intern\').', 0, '2026-12-27 04:46:38'),
(121, 1, 2, '4469179012', 'Junior AI Engineer', 'WonderBotz', 'Ahmedabad, Gujarat, India', 'LinkedIn Live', 'https://in.linkedin.com/jobs/view/junior-ai-engineer-at-wonderbotz-4469179012?position=3&pageNum=0&refId=RLHdurXPTIw7sF13wgqeCg%3D%3D&trackingId=SH%2FsIYN9QJhy3Pz9Qgvyuw%3D%3D', '3 months ago', 'Live LinkedIn opportunity found: Junior AI Engineer at WonderBotz in Ahmedabad, Gujarat, India (search: \'ai intern\').', 0, '2026-12-27 05:09:25'),
(122, 1, 2, '4503795846', 'Search Engine Optimization (SEO) Internship in Ahmedabad', 'E2M', 'Ahmedabad, Gujarat, India', 'LinkedIn Live', 'https://in.linkedin.com/jobs/view/search-engine-optimization-seo-internship-in-ahmedabad-at-e2m-4503795846?position=4&pageNum=0&refId=RLHdurXPTIw7sF13wgqeCg%3D%3D&trackingId=8Z5RQpwd09IzOqDtprp75A%3D%3D', '1 week ago', 'Live LinkedIn opportunity found: Search Engine Optimization (SEO) Internship in Ahmedabad at E2M in Ahmedabad, Gujarat, India (search: \'ai intern\').', 0, '2026-12-27 05:09:25'),
(123, 1, 2, '4501219570', 'Sales & Marketing Associate (Interns)', 'iCreative Technologies', 'Ahmedabad, Gujarat, India', 'LinkedIn Live', 'https://in.linkedin.com/jobs/view/sales-marketing-associate-interns-at-icreative-technologies-4501219570?position=5&pageNum=0&refId=RLHdurXPTIw7sF13wgqeCg%3D%3D&trackingId=sd1HEvzOxyVJXFkQJvbUkQ%3D%3D', '1 week ago', 'Live LinkedIn opportunity found: Sales & Marketing Associate (Interns) at iCreative Technologies in Ahmedabad, Gujarat, India (search: \'ai intern\').', 0, '2026-12-27 05:09:25'),
(124, 1, 2, '4410039363', 'Associate AI Engineer', 'E2M', 'Ahmedabad, Gujarat, India', 'LinkedIn Live', 'https://in.linkedin.com/jobs/view/associate-ai-engineer-at-e2m-4410039363?position=6&pageNum=0&refId=RLHdurXPTIw7sF13wgqeCg%3D%3D&trackingId=TIzUym8At5xY7ju6lByoJw%3D%3D', '7 months ago', 'Live LinkedIn opportunity found: Associate AI Engineer at E2M in Ahmedabad, Gujarat, India (search: \'ai intern\').', 0, '2026-12-27 05:09:25'),
(125, 1, 2, '4477661402', 'Content & Social Media Intern', 'KAI Nest', 'Greater Ahmedabad Area', 'LinkedIn Live', 'https://in.linkedin.com/jobs/view/content-social-media-intern-at-kai-nest-4477661402?position=7&pageNum=0&refId=RLHdurXPTIw7sF13wgqeCg%3D%3D&trackingId=5%2BiTinvJsnerj%2BYqMrChsQ%3D%3D', '2 months ago', 'Live LinkedIn opportunity found: Content & Social Media Intern at KAI Nest in Greater Ahmedabad Area (search: \'ai intern\').', 0, '2026-12-27 05:09:25'),
(126, 1, 2, '4497861792', 'Digital Marketing Internship in Ahmedabad', 'Sedani Digital ( Ptenote.com  PlaceMeRight.com )', 'Ahmedabad, Gujarat, India', 'LinkedIn Live', 'https://in.linkedin.com/jobs/view/digital-marketing-internship-in-ahmedabad-at-sedani-digital-ptenote-com-placemeright-com-4497861792?position=8&pageNum=0&refId=RLHdurXPTIw7sF13wgqeCg%3D%3D&trackingId=8yzlsZ49M%2BGSndgbsbE9xQ%3D%3D', '3 weeks ago', 'Live LinkedIn opportunity found: Digital Marketing Internship in Ahmedabad at Sedani Digital ( Ptenote.com  PlaceMeRight.com ) in Ahmedabad, Gujarat, India (search: \'ai intern\').', 0, '2026-12-27 05:09:25'),
(127, 1, 2, '4426488834', 'Digital Marketing Intern', 'Wishtree Technologies', 'Ahmedabad, Gujarat, India', 'LinkedIn Live', 'https://in.linkedin.com/jobs/view/digital-marketing-intern-at-wishtree-technologies-4426488834?position=9&pageNum=0&refId=RLHdurXPTIw7sF13wgqeCg%3D%3D&trackingId=goxJXbVkZiczeCazLe%2Fpbg%3D%3D', '6 months ago', 'Live LinkedIn opportunity found: Digital Marketing Intern at Wishtree Technologies in Ahmedabad, Gujarat, India (search: \'ai intern\').', 0, '2026-12-27 05:09:25'),
(128, 1, 2, '4502519351', 'Growth marketing & Content Internship', 'Town Plan Map', 'Ahmedabad, Gujarat, India', 'LinkedIn Live', 'https://in.linkedin.com/jobs/view/growth-marketing-content-internship-at-town-plan-map-4502519351?position=10&pageNum=0&refId=RLHdurXPTIw7sF13wgqeCg%3D%3D&trackingId=Ezh7xR%2FiojILfYR28CBXLQ%3D%3D', '1 week ago', 'Live LinkedIn opportunity found: Growth marketing & Content Internship at Town Plan Map in Ahmedabad, Gujarat, India (search: \'ai intern\').', 0, '2026-12-27 05:09:25'),
(129, 1, 2, '4503167337', 'Sales and Marketing Executive', 'Techlusion', 'Ahmedabad, Gujarat, India', 'LinkedIn Live', 'https://in.linkedin.com/jobs/view/sales-and-marketing-executive-at-techlusion-4503167337?position=11&pageNum=0&refId=RLHdurXPTIw7sF13wgqeCg%3D%3D&trackingId=HOtcE4FlsFujLC1h%2BuTvjA%3D%3D', '3 days ago', 'Live LinkedIn opportunity found: Sales and Marketing Executive at Techlusion in Ahmedabad, Gujarat, India (search: \'ai intern\').', 0, '2026-12-27 05:09:25'),
(130, 1, 2, '4412282335', 'Sales Development Internship', 'AI CERTs® - India', 'Gandhinagar, Gujarat, India', 'LinkedIn Live', 'https://in.linkedin.com/jobs/view/sales-development-internship%C2%A0-at-ai-certs%C2%AE-india-4412282335?position=12&pageNum=0&refId=RLHdurXPTIw7sF13wgqeCg%3D%3D&trackingId=DA5zN0jsOssu35m2MKBetQ%3D%3D', '7 months ago', 'Live LinkedIn opportunity found: Sales Development Internship at AI CERTs® - India in Gandhinagar, Gujarat, India (search: \'ai intern\').', 0, '2026-12-27 05:09:25'),
(131, 1, 2, '4503199536', 'Social Media Executive', 'Acuity Digital Agency', 'Ahmedabad, Gujarat, India', 'LinkedIn Live', 'https://in.linkedin.com/jobs/view/social-media-executive-at-acuity-digital-agency-4503199536?position=13&pageNum=0&refId=RLHdurXPTIw7sF13wgqeCg%3D%3D&trackingId=3kp5hMYwk7fDK0KDbheEHA%3D%3D', '2 days ago', 'Live LinkedIn opportunity found: Social Media Executive at Acuity Digital Agency in Ahmedabad, Gujarat, India (search: \'ai intern\').', 0, '2026-12-27 05:09:25'),
(132, 1, 2, '4475499176', 'Business Development Executive (BDE) Intern', 'SNB Innovations', 'Ahmedabad, Gujarat, India', 'LinkedIn Live', 'https://in.linkedin.com/jobs/view/business-development-executive-bde-intern-at-snb-innovations-4475499176?position=14&pageNum=0&refId=RLHdurXPTIw7sF13wgqeCg%3D%3D&trackingId=QslJT01414pFw0fHxQ29Yg%3D%3D', '2 months ago', 'Live LinkedIn opportunity found: Business Development Executive (BDE) Intern at SNB Innovations in Ahmedabad, Gujarat, India (search: \'ai intern\').', 0, '2026-12-27 05:09:25'),
(167, 1, 2, '4504022239', 'Senior Software Engineer - Python', 'Codal', 'Ahmedabad, Gujarat, India', 'LinkedIn Live', 'https://in.linkedin.com/jobs/view/senior-software-engineer-python-at-codal-4504022239?position=1&pageNum=0&refId=QN3Gx40y%2FuV05Vq8n44SQA%3D%3D&trackingId=ttnxmK2pIonwUoq3x5c0lw%3D%3D', '5 days ago', 'Live LinkedIn opportunity found: Senior Software Engineer - Python at Codal in Ahmedabad, Gujarat, India (search: \'sde\').', 0, '2026-12-27 05:13:06'),
(168, 1, 2, '4499556428', 'Senior .NET Core Developer', 'Tata Electronics', 'Ahmedabad, Gujarat, India', 'LinkedIn Live', 'https://in.linkedin.com/jobs/view/senior-net-core-developer-at-tata-electronics-4499556428?position=2&pageNum=0&refId=QN3Gx40y%2FuV05Vq8n44SQA%3D%3D&trackingId=aBZqWheZuDmKQqCtjZc9FA%3D%3D', '2 weeks ago', 'Live LinkedIn opportunity found: Senior .NET Core Developer at Tata Electronics in Ahmedabad, Gujarat, India (search: \'sde\').', 0, '2026-12-27 05:13:07'),
(169, 1, 2, '4499192031', 'Senior Platform Software Engineer', 'Oracle', 'Ahmedabad, Gujarat, India', 'LinkedIn Live', 'https://in.linkedin.com/jobs/view/senior-platform-software-engineer-at-oracle-4499192031?position=3&pageNum=0&refId=QN3Gx40y%2FuV05Vq8n44SQA%3D%3D&trackingId=b8tpMvlJP%2BIUOog%2Feqdmwg%3D%3D', '2 weeks ago', 'Live LinkedIn opportunity found: Senior Platform Software Engineer at Oracle in Ahmedabad, Gujarat, India (search: \'sde\').', 0, '2026-12-27 05:13:07'),
(170, 1, 2, '4354499259', 'Software Engineer/Sr. Software Engineer (.Net + React Full Stack Developer)', 'AaNeel', 'Greater Ahmedabad Area', 'LinkedIn Live', 'https://in.linkedin.com/jobs/view/software-engineer-sr-software-engineer-net-%2B-react-full-stack-developer-at-aaneel-4354499259?position=4&pageNum=0&refId=QN3Gx40y%2FuV05Vq8n44SQA%3D%3D&trackingId=7LTqF95pio696TC9lyom8A%3D%3D', '11 months ago', 'Live LinkedIn opportunity found: Software Engineer/Sr. Software Engineer (.Net + React Full Stack Developer) at AaNeel in Greater Ahmedabad Area (search: \'sde\').', 0, '2026-12-27 05:13:07'),
(171, 1, 2, '4443990277', '.NET Developer', 'Techies Institute', 'Ahmedabad, Gujarat, India', 'LinkedIn Live', 'https://in.linkedin.com/jobs/view/net-developer-at-techies-institute-4443990277?position=5&pageNum=0&refId=QN3Gx40y%2FuV05Vq8n44SQA%3D%3D&trackingId=vu6riLZENEOmiqlzv6K4AA%3D%3D', '5 months ago', 'Live LinkedIn opportunity found: .NET Developer at Techies Institute in Ahmedabad, Gujarat, India (search: \'sde\').', 0, '2026-12-27 05:13:07'),
(172, 1, 2, '4501162615', 'Senior Platform Software Engineer (C/C++ Language)', 'Oracle', 'Ahmedabad, Gujarat, India', 'LinkedIn Live', 'https://in.linkedin.com/jobs/view/senior-platform-software-engineer-c-c%2B%2B-language-at-oracle-4501162615?position=6&pageNum=0&refId=QN3Gx40y%2FuV05Vq8n44SQA%3D%3D&trackingId=zHU0mpnKOV%2F3X2ONNWUsYA%3D%3D', '1 week ago', 'Live LinkedIn opportunity found: Senior Platform Software Engineer (C/C++ Language) at Oracle in Ahmedabad, Gujarat, India (search: \'sde\').', 0, '2026-12-27 05:13:07'),
(173, 1, 2, '4505901837', 'Java Full Stack Developer', 'Apexon', 'Ahmedabad, Gujarat, India', 'LinkedIn Live', 'https://in.linkedin.com/jobs/view/java-full-stack-developer-at-apexon-4505901837?position=7&pageNum=0&refId=QN3Gx40y%2FuV05Vq8n44SQA%3D%3D&trackingId=AZJshv21nP03F%2FRIXiPxew%3D%3D', '2 days ago', 'Live LinkedIn opportunity found: Java Full Stack Developer at Apexon in Ahmedabad, Gujarat, India (search: \'sde\').', 0, '2026-12-27 05:13:07'),
(174, 1, 2, '4492295117', 'Dotnet Developer', 'Prudent Corporate Advisory Services Ltd.', 'Ahmedabad, Gujarat, India', 'LinkedIn Live', 'https://in.linkedin.com/jobs/view/dotnet-developer-at-prudent-corporate-advisory-services-ltd-4492295117?position=8&pageNum=0&refId=QN3Gx40y%2FuV05Vq8n44SQA%3D%3D&trackingId=rOiD6GnOxbw0iBE4Af9DDA%3D%3D', '1 week ago', 'Live LinkedIn opportunity found: Dotnet Developer at Prudent Corporate Advisory Services Ltd. in Ahmedabad, Gujarat, India (search: \'sde\').', 0, '2026-12-27 05:13:07'),
(175, 1, 2, '4441302432', 'Sr. Python Developer', 'Simform', 'Ahmedabad, Gujarat, India', 'LinkedIn Live', 'https://in.linkedin.com/jobs/view/sr-python-developer-at-simform-4441302432?position=9&pageNum=0&refId=QN3Gx40y%2FuV05Vq8n44SQA%3D%3D&trackingId=7mZxB4sj7d1tI58lCyzULA%3D%3D', '6 months ago', 'Live LinkedIn opportunity found: Sr. Python Developer at Simform in Ahmedabad, Gujarat, India (search: \'sde\').', 0, '2026-12-27 05:13:07'),
(177, 1, 2, '4497607584', 'Senior Software Engineer- .Net+Angular', 'Azilen Technologies', 'Ahmedabad, Gujarat, India', 'LinkedIn Live', 'https://in.linkedin.com/jobs/view/senior-software-engineer-net%2Bangular-at-azilen-technologies-4497607584?position=11&pageNum=0&refId=QN3Gx40y%2FuV05Vq8n44SQA%3D%3D&trackingId=xL9WAmHTOY5Kld5xsbnA3w%3D%3D', '3 weeks ago', 'Live LinkedIn opportunity found: Senior Software Engineer- .Net+Angular at Azilen Technologies in Ahmedabad, Gujarat, India (search: \'sde\').', 0, '2026-12-27 05:13:07'),
(178, 1, 2, '4405852803', 'Senior .NET Developer', 'GSC Technolabs', 'Ahmedabad, Gujarat, India', 'LinkedIn Live', 'https://in.linkedin.com/jobs/view/senior-net-developer-at-gsc-technolabs-4405852803?position=12&pageNum=0&refId=QN3Gx40y%2FuV05Vq8n44SQA%3D%3D&trackingId=OknD6aBI3v0lLu9R%2FtmJww%3D%3D', '8 months ago', 'Live LinkedIn opportunity found: Senior .NET Developer at GSC Technolabs in Ahmedabad, Gujarat, India (search: \'sde\').', 0, '2026-12-27 05:13:07'),
(179, 1, 2, '4478085342', 'Senior Software Engineer - Full Stack', 'Codal', 'Ahmedabad, Gujarat, India', 'LinkedIn Live', 'https://in.linkedin.com/jobs/view/senior-software-engineer-full-stack-at-codal-4478085342?position=13&pageNum=0&refId=QN3Gx40y%2FuV05Vq8n44SQA%3D%3D&trackingId=oqdirTHoU55LxtH2UfGzPw%3D%3D', '1 month ago', 'Live LinkedIn opportunity found: Senior Software Engineer - Full Stack at Codal in Ahmedabad, Gujarat, India (search: \'sde\').', 0, '2026-12-27 05:13:07'),
(180, 1, 2, '4504264525', 'Dotnet Developer', 'TM Softech', 'Ahmedabad, Gujarat, India', 'LinkedIn Live', 'https://in.linkedin.com/jobs/view/dotnet-developer-at-tm-softech-4504264525?position=14&pageNum=0&refId=QN3Gx40y%2FuV05Vq8n44SQA%3D%3D&trackingId=UeczzGiqyn9U%2BCyomJydnw%3D%3D', '1 day ago', 'Live LinkedIn opportunity found: Dotnet Developer at TM Softech in Ahmedabad, Gujarat, India (search: \'sde\').', 0, '2026-12-27 05:13:07'),
(181, 1, 2, '4304116522', 'Software Developer (.NET Core)', 'Blobstation', 'Daskroi, Gujarat, India', 'LinkedIn Live', 'https://in.linkedin.com/jobs/view/software%C2%A0developer-net-core-at-blobstation-4304116522?position=15&pageNum=0&refId=QN3Gx40y%2FuV05Vq8n44SQA%3D%3D&trackingId=TbW9KdrHll91vjjtRG97WA%3D%3D', '1 year ago', 'Live LinkedIn opportunity found: Software Developer (.NET Core) at Blobstation in Daskroi, Gujarat, India (search: \'sde\').', 0, '2026-12-27 05:13:07'),
(182, 1, 2, '4400168457', 'Software Engineer – Full Stack Development – .Net Core', 'BrillBrains Technolabs', 'Ahmedabad, Gujarat, India', 'LinkedIn Live', 'https://in.linkedin.com/jobs/view/software-engineer-%E2%80%93-full-stack-development-%E2%80%93-net-core-at-brillbrains-technolabs-4400168457?position=16&pageNum=0&refId=QN3Gx40y%2FuV05Vq8n44SQA%3D%3D&trackingId=a%2Fr7kGKx4MiuhtyKhm19%2Fw%3D%3D', '8 months ago', 'Live LinkedIn opportunity found: Software Engineer – Full Stack Development – .Net Core at BrillBrains Technolabs in Ahmedabad, Gujarat, India (search: \'sde\').', 0, '2026-12-27 05:13:07'),
(183, 1, 2, '4475052761', 'Interesting Job Opportunity: IndiaNIC Infotech - Server Side Developer - .Net', 'IndiaNIC Infotech Limited', 'Ahmedabad, Gujarat, India', 'LinkedIn Live', 'https://in.linkedin.com/jobs/view/interesting-job-opportunity-indianic-infotech-server-side-developer-net-at-indianic-infotech-limited-4475052761?position=17&pageNum=0&refId=QN3Gx40y%2FuV05Vq8n44SQA%3D%3D&trackingId=CKOKMvksF6sxSOq0oUd6qg%3D%3D', '2 months ago', 'Live LinkedIn opportunity found: Interesting Job Opportunity: IndiaNIC Infotech - Server Side Developer - .Net at IndiaNIC Infotech Limited in Ahmedabad, Gujarat, India (search: \'sde\').', 0, '2026-12-27 05:13:07'),
(184, 1, 2, '4405643887', 'Python', 'ConceptServe Technologies', 'Ahmedabad, Gujarat, India', 'LinkedIn Live', 'https://in.linkedin.com/jobs/view/python-at-conceptserve-technologies-4405643887?position=18&pageNum=0&refId=QN3Gx40y%2FuV05Vq8n44SQA%3D%3D&trackingId=lBrWsegCP9naakWHJekZkA%3D%3D', '8 months ago', 'Live LinkedIn opportunity found: Python at ConceptServe Technologies in Ahmedabad, Gujarat, India (search: \'sde\').', 0, '2026-12-27 05:13:07'),
(185, 1, 2, '4306123400', 'NodeJS Developer', 'i2TECHS', 'Ahmedabad, Gujarat, India', 'LinkedIn Live', 'https://in.linkedin.com/jobs/view/nodejs-developer-at-i2techs-4306123400?position=19&pageNum=0&refId=QN3Gx40y%2FuV05Vq8n44SQA%3D%3D&trackingId=JojUlim1SeknbD5OYoAC8Q%3D%3D', '1 year ago', 'Live LinkedIn opportunity found: NodeJS Developer at i2TECHS in Ahmedabad, Gujarat, India (search: \'sde\').', 0, '2026-12-27 05:13:07'),
(187, 1, 2, '4306129248', 'Flutter Developer', 'Coreway Solution', 'Ahmedabad, Gujarat, India', 'LinkedIn Live', 'https://in.linkedin.com/jobs/view/flutter-developer-at-coreway-solution-4306129248?position=21&pageNum=0&refId=QN3Gx40y%2FuV05Vq8n44SQA%3D%3D&trackingId=FlwDC7X%2FQcsjAqAlWd%2B68g%3D%3D', '1 year ago', 'Live LinkedIn opportunity found: Flutter Developer at Coreway Solution in Ahmedabad, Gujarat, India (search: \'sde\').', 0, '2026-12-27 05:13:07'),
(188, 1, 2, '4493431297', 'ASP.NET MVC/Core Developer', 'PRISHUSOFT', 'Ahmedabad, Gujarat, India', 'LinkedIn Live', 'https://in.linkedin.com/jobs/view/asp-net-mvc-core-developer-at-prishusoft-4493431297?position=22&pageNum=0&refId=QN3Gx40y%2FuV05Vq8n44SQA%3D%3D&trackingId=vettot8awVGZz1gXxCQ%2FZQ%3D%3D', '1 month ago', 'Live LinkedIn opportunity found: ASP.NET MVC/Core Developer at PRISHUSOFT in Ahmedabad, Gujarat, India (search: \'sde\').', 0, '2026-12-27 05:13:07'),
(189, 1, 2, '4431798452', 'Senior Software Engineer (Microsoft Technologies+ AI)', 'Artic Consulting', 'Ahmedabad, Gujarat, India', 'LinkedIn Live', 'https://in.linkedin.com/jobs/view/senior-software-engineer-microsoft-technologies%2B-ai-at-artic-consulting-4431798452?position=23&pageNum=0&refId=QN3Gx40y%2FuV05Vq8n44SQA%3D%3D&trackingId=ULcfLj7i0wvFgwPj6iG3UQ%3D%3D', '6 months ago', 'Live LinkedIn opportunity found: Senior Software Engineer (Microsoft Technologies+ AI) at Artic Consulting in Ahmedabad, Gujarat, India (search: \'sde\').', 0, '2026-12-27 05:13:07'),
(190, 1, 2, '4441178832', 'Fullstack Developer (.NET + Angular)', 'Cognitionteam', 'Greater Ahmedabad Area', 'LinkedIn Live', 'https://in.linkedin.com/jobs/view/fullstack-developer-net-%2B-angular-at-cognitionteam-4441178832?position=24&pageNum=0&refId=QN3Gx40y%2FuV05Vq8n44SQA%3D%3D&trackingId=duf54bVHPFkVKy7gdlJVcw%3D%3D', '5 months ago', 'Live LinkedIn opportunity found: Fullstack Developer (.NET + Angular) at Cognitionteam in Greater Ahmedabad Area (search: \'sde\').', 0, '2026-12-27 05:13:07'),
(192, 1, 2, '4480650316', 'Jr. Full Stack Laravel Developer', 'Webito', 'Ahmedabad, Gujarat, India', 'LinkedIn Live', 'https://in.linkedin.com/jobs/view/jr-full-stack-laravel-developer-at-webito-4480650316?position=26&pageNum=0&refId=QN3Gx40y%2FuV05Vq8n44SQA%3D%3D&trackingId=flzf8%2B4UMvyhlT1Ka%2BHaxg%3D%3D', '2 months ago', 'Live LinkedIn opportunity found: Jr. Full Stack Laravel Developer at Webito in Ahmedabad, Gujarat, India (search: \'sde\').', 0, '2026-12-27 05:13:07'),
(193, 1, 2, '4496854933', 'Full Stack Engineer', 'Adept Global', 'Ahmedabad, Gujarat, India', 'LinkedIn Live', 'https://in.linkedin.com/jobs/view/full-stack-engineer-at-adept-global-4496854933?position=27&pageNum=0&refId=QN3Gx40y%2FuV05Vq8n44SQA%3D%3D&trackingId=6nzKF9uDv1RQQPtQ8XODEg%3D%3D', '2 weeks ago', 'Live LinkedIn opportunity found: Full Stack Engineer at Adept Global in Ahmedabad, Gujarat, India (search: \'sde\').', 0, '2026-12-27 05:13:07'),
(194, 1, 2, '4447809355', 'Software Engineer (.NET + AI)', 'Artic Consulting', 'Ahmedabad, Gujarat, India', 'LinkedIn Live', 'https://in.linkedin.com/jobs/view/software-engineer-net-%2B-ai-at-artic-consulting-4447809355?position=28&pageNum=0&refId=QN3Gx40y%2FuV05Vq8n44SQA%3D%3D&trackingId=a%2BIgoZzA8zQ%2BQ7ZHz4rdTA%3D%3D', '4 months ago', 'Live LinkedIn opportunity found: Software Engineer (.NET + AI) at Artic Consulting in Ahmedabad, Gujarat, India (search: \'sde\').', 0, '2026-12-27 05:13:07'),
(195, 1, 2, '4496922944', 'Senior Full-Stack Engineer – (React / TypeScript / Python / Snowflake)', 'Trading Technologies', 'Greater Ahmedabad Area', 'LinkedIn Live', 'https://in.linkedin.com/jobs/view/senior-full-stack-engineer-%E2%80%93-react-typescript-python-snowflake-at-trading-technologies-4496922944?position=29&pageNum=0&refId=QN3Gx40y%2FuV05Vq8n44SQA%3D%3D&trackingId=bUHPAZQyFHV1l2%2BHZA0cMw%3D%3D', '2 days ago', 'Live LinkedIn opportunity found: Senior Full-Stack Engineer – (React / TypeScript / Python / Snowflake) at Trading Technologies in Greater Ahmedabad Area (search: \'sde\').', 0, '2026-12-27 05:13:07'),
(196, 1, 2, '4496773403', 'Senior Software Engineer (.Net Full Stack Developer)', 'PairSoft', 'Ahmedabad, Gujarat, India', 'LinkedIn Live', 'https://in.linkedin.com/jobs/view/senior-software-engineer-net-full-stack-developer-at-pairsoft-4496773403?position=30&pageNum=0&refId=QN3Gx40y%2FuV05Vq8n44SQA%3D%3D&trackingId=40r3fjuqkOKF5HiKxUP6qA%3D%3D', '3 weeks ago', 'Live LinkedIn opportunity found: Senior Software Engineer (.Net Full Stack Developer) at PairSoft in Ahmedabad, Gujarat, India (search: \'sde\').', 0, '2026-12-27 05:13:07'),
(197, 1, 2, '4501433527', 'Senior Python Developer', 'unreconciled', 'Ahmedabad, Gujarat, India', 'LinkedIn Live', 'https://in.linkedin.com/jobs/view/senior-python-developer-at-unreconciled-4501433527?position=31&pageNum=0&refId=QN3Gx40y%2FuV05Vq8n44SQA%3D%3D&trackingId=6VmKO0AqXITSYdJQKL7nbQ%3D%3D', '1 week ago', 'Live LinkedIn opportunity found: Senior Python Developer at unreconciled in Ahmedabad, Gujarat, India (search: \'sde\').', 0, '2026-12-27 05:13:07'),
(198, 1, 2, '4505164598', 'Full Stack Developer', 'Kaizenith Technologies', 'Greater Ahmedabad Area', 'LinkedIn Live', 'https://in.linkedin.com/jobs/view/full-stack-developer-at-kaizenith-technologies-4505164598?position=32&pageNum=0&refId=QN3Gx40y%2FuV05Vq8n44SQA%3D%3D&trackingId=I%2F8HcaBNRGpXAyBoub7gTg%3D%3D', '4 days ago', 'Live LinkedIn opportunity found: Full Stack Developer at Kaizenith Technologies in Greater Ahmedabad Area (search: \'sde\').', 0, '2026-12-27 05:13:07'),
(199, 1, 2, '4422394473', 'Full Stack Developer', 'E2M', 'Ahmedabad, Gujarat, India', 'LinkedIn Live', 'https://in.linkedin.com/jobs/view/full-stack-developer-at-e2m-4422394473?position=33&pageNum=0&refId=QN3Gx40y%2FuV05Vq8n44SQA%3D%3D&trackingId=wI2wDuJIwbVxZpjI2f1Xhg%3D%3D', '6 months ago', 'Live LinkedIn opportunity found: Full Stack Developer at E2M in Ahmedabad, Gujarat, India (search: \'sde\').', 0, '2026-12-27 05:13:07'),
(200, 1, 2, '4496834985', 'Senior Full-Stack Engineer – (React / TypeScript / Python / Snowflake)', 'Neurensic', 'Greater Ahmedabad Area', 'LinkedIn Live', 'https://in.linkedin.com/jobs/view/senior-full-stack-engineer-%E2%80%93-react-typescript-python-snowflake-at-neurensic-4496834985?position=34&pageNum=0&refId=QN3Gx40y%2FuV05Vq8n44SQA%3D%3D&trackingId=E2o0sqGnAc0oYzdH65NwLQ%3D%3D', '2 weeks ago', 'Live LinkedIn opportunity found: Senior Full-Stack Engineer – (React / TypeScript / Python / Snowflake) at Neurensic in Greater Ahmedabad Area (search: \'sde\').', 0, '2026-12-27 05:13:07'),
(201, 1, 2, '4483632901', 'Golang Developer', 'Armakuni', 'Ahmedabad, Gujarat, India', 'LinkedIn Live', 'https://in.linkedin.com/jobs/view/golang-developer-at-armakuni-4483632901?position=35&pageNum=0&refId=QN3Gx40y%2FuV05Vq8n44SQA%3D%3D&trackingId=xWxZzfmj%2F%2B6%2BkFpnPLkAuw%3D%3D', '2 months ago', 'Live LinkedIn opportunity found: Golang Developer at Armakuni in Ahmedabad, Gujarat, India (search: \'sde\').', 0, '2026-12-27 05:13:07'),
(202, 1, 2, '4448359757', 'Custom Software Engineer', 'Accenture in India', 'Ahmedabad, Gujarat, India', 'LinkedIn Live', 'https://in.linkedin.com/jobs/view/custom-software-engineer-at-accenture-in-india-4448359757?position=36&pageNum=0&refId=QN3Gx40y%2FuV05Vq8n44SQA%3D%3D&trackingId=ormqOwNaMRkvJ73sPaK4kA%3D%3D', '3 months ago', 'Live LinkedIn opportunity found: Custom Software Engineer at Accenture in India in Ahmedabad, Gujarat, India (search: \'sde\').', 0, '2026-12-27 05:13:07'),
(203, 1, 2, '4411183852', 'MERN Stack Developer & Node.js Developer', 'Securis360 Inc.', 'Ahmedabad, Gujarat, India', 'LinkedIn Live', 'https://in.linkedin.com/jobs/view/mern-stack-developer-node-js-developer-at-securis360-inc-4411183852?position=37&pageNum=0&refId=QN3Gx40y%2FuV05Vq8n44SQA%3D%3D&trackingId=%2FX%2FlDEbT2jX5E0Ae2tE%2FMQ%3D%3D', '7 months ago', 'Live LinkedIn opportunity found: MERN Stack Developer & Node.js Developer at Securis360 Inc. in Ahmedabad, Gujarat, India (search: \'sde\').', 0, '2026-12-27 05:13:07'),
(204, 1, 2, '4481305947', 'Software Engineer', 'Otelier', 'Ahmedabad, Gujarat, India', 'LinkedIn Live', 'https://in.linkedin.com/jobs/view/software-engineer-at-otelier-4481305947?position=38&pageNum=0&refId=QN3Gx40y%2FuV05Vq8n44SQA%3D%3D&trackingId=WhxpaF5Kl0s0nD0pIKroEw%3D%3D', '2 months ago', 'Live LinkedIn opportunity found: Software Engineer at Otelier in Ahmedabad, Gujarat, India (search: \'sde\').', 0, '2026-12-27 05:13:07'),
(205, 1, 2, '4505171034', 'Senior Software Engineer', 'Tipsons Group', 'Ahmedabad, Gujarat, India', 'LinkedIn Live', 'https://in.linkedin.com/jobs/view/senior-software-engineer-at-tipsons-group-4505171034?position=39&pageNum=0&refId=QN3Gx40y%2FuV05Vq8n44SQA%3D%3D&trackingId=TlIKa7Hz%2BVu6sovtq0ut9w%3D%3D', '4 days ago', 'Live LinkedIn opportunity found: Senior Software Engineer at Tipsons Group in Ahmedabad, Gujarat, India (search: \'sde\').', 0, '2026-12-27 05:13:07'),
(206, 1, 2, '4437933803', 'Laravel PHP Developer', 'Weboon Technologies', 'Ahmedabad, Gujarat, India', 'LinkedIn Live', 'https://in.linkedin.com/jobs/view/laravel-php-developer-at-weboon-technologies-4437933803?position=40&pageNum=0&refId=QN3Gx40y%2FuV05Vq8n44SQA%3D%3D&trackingId=COlNv81GT%2B%2Fu%2BrAEygQiGA%3D%3D', '5 months ago', 'Live LinkedIn opportunity found: Laravel PHP Developer at Weboon Technologies in Ahmedabad, Gujarat, India (search: \'sde\').', 0, '2026-12-27 05:13:07'),
(207, 1, 2, '4489757515', 'Assistant Manager', 'Adani Enterprises Limited', 'Ahmedabad, Gujarat, India', 'LinkedIn Live', 'https://in.linkedin.com/jobs/view/assistant-manager-at-adani-enterprises-limited-4489757515?position=41&pageNum=0&refId=QN3Gx40y%2FuV05Vq8n44SQA%3D%3D&trackingId=jJfSZGrK%2BNA2pnqrnSLnxQ%3D%3D', '2 weeks ago', 'Live LinkedIn opportunity found: Assistant Manager at Adani Enterprises Limited in Ahmedabad, Gujarat, India (search: \'sde\').', 0, '2026-12-27 05:13:07'),
(208, 1, 2, '4439491152', 'Fullstack Developer (React JS+ React Native)', 'Cognitionteam', 'Greater Ahmedabad Area', 'LinkedIn Live', 'https://in.linkedin.com/jobs/view/fullstack-developer-react-js%2B-react-native-at-cognitionteam-4439491152?position=42&pageNum=0&refId=QN3Gx40y%2FuV05Vq8n44SQA%3D%3D&trackingId=ZSinSPQQFuzHg%2BTXrPzRPA%3D%3D', '5 months ago', 'Live LinkedIn opportunity found: Fullstack Developer (React JS+ React Native) at Cognitionteam in Greater Ahmedabad Area (search: \'sde\').', 0, '2026-12-27 05:13:07'),
(209, 1, 2, '4400164514', 'Software Engineer – Full Stack Development – PHP', 'BrillBrains Technolabs', 'Ahmedabad, Gujarat, India', 'LinkedIn Live', 'https://in.linkedin.com/jobs/view/software-engineer-%E2%80%93-full-stack-development-%E2%80%93-php-at-brillbrains-technolabs-4400164514?position=43&pageNum=0&refId=QN3Gx40y%2FuV05Vq8n44SQA%3D%3D&trackingId=9pr8m9aloOhXBvfnEvIUfA%3D%3D', '8 months ago', 'Live LinkedIn opportunity found: Software Engineer – Full Stack Development – PHP at BrillBrains Technolabs in Ahmedabad, Gujarat, India (search: \'sde\').', 0, '2026-12-27 05:13:07'),
(210, 1, 2, '4498644362', 'Senior Full-Stack Engineer – (React / TypeScript / Python / Snowflake)', 'RCM-X', 'Greater Ahmedabad Area', 'LinkedIn Live', 'https://in.linkedin.com/jobs/view/senior-full-stack-engineer-%E2%80%93-react-typescript-python-snowflake-at-rcm-x-4498644362?position=44&pageNum=0&refId=QN3Gx40y%2FuV05Vq8n44SQA%3D%3D&trackingId=fw5NGZaEAXDtbNLzLPfJvw%3D%3D', '2 weeks ago', 'Live LinkedIn opportunity found: Senior Full-Stack Engineer – (React / TypeScript / Python / Snowflake) at RCM-X in Greater Ahmedabad Area (search: \'sde\').', 0, '2026-12-27 05:13:07'),
(211, 1, 2, '4301772953', 'Software Developer', 'Blobstation', 'Daskroi, Gujarat, India', 'LinkedIn Live', 'https://in.linkedin.com/jobs/view/software-developer-at-blobstation-4301772953?position=45&pageNum=0&refId=QN3Gx40y%2FuV05Vq8n44SQA%3D%3D&trackingId=5MTZY40L0HaqOHzyHpJ6Ew%3D%3D', '1 year ago', 'Live LinkedIn opportunity found: Software Developer at Blobstation in Daskroi, Gujarat, India (search: \'sde\').', 0, '2026-12-27 05:13:07'),
(212, 1, 2, '4503019880', 'Software Engineer- Delphi', 'PairSoft', 'Ahmedabad, Gujarat, India', 'LinkedIn Live', 'https://in.linkedin.com/jobs/view/software-engineer-delphi-at-pairsoft-4503019880?position=46&pageNum=0&refId=QN3Gx40y%2FuV05Vq8n44SQA%3D%3D&trackingId=vCdu87MEmyzs4qSqsP9K6A%3D%3D', '1 week ago', 'Live LinkedIn opportunity found: Software Engineer- Delphi at PairSoft in Ahmedabad, Gujarat, India (search: \'sde\').', 0, '2026-12-27 05:13:07'),
(213, 1, 2, '4495938145', 'PHP Laravel Developer', 'Parex Technologies Pvt. Ltd.', 'Ahmedabad, Gujarat, India', 'LinkedIn Live', 'https://in.linkedin.com/jobs/view/php-laravel-developer-at-parex-technologies-pvt-ltd-4495938145?position=47&pageNum=0&refId=QN3Gx40y%2FuV05Vq8n44SQA%3D%3D&trackingId=h81mbqtzVZmvlC%2BvWnWNmw%3D%3D', '3 weeks ago', 'Live LinkedIn opportunity found: PHP Laravel Developer at Parex Technologies Pvt. Ltd. in Ahmedabad, Gujarat, India (search: \'sde\').', 0, '2026-12-27 05:13:07'),
(214, 1, 2, '4496708965', 'Software Engineer', 'Cisco', 'Ahmedabad, Gujarat, India', 'LinkedIn Live', 'https://in.linkedin.com/jobs/view/software-engineer-at-cisco-4496708965?position=48&pageNum=0&refId=QN3Gx40y%2FuV05Vq8n44SQA%3D%3D&trackingId=DQQ1no2mJU7Ko7GPF7Lpyg%3D%3D', '4 days ago', 'Live LinkedIn opportunity found: Software Engineer at Cisco in Ahmedabad, Gujarat, India (search: \'sde\').', 0, '2026-12-27 05:13:07'),
(215, 1, 2, '4499486669', 'Senior Full-Stack Engineer – (React / TypeScript / Python / Snowflake)', 'Pacific Asia Tech Trade Inc', 'Greater Ahmedabad Area', 'LinkedIn Live', 'https://in.linkedin.com/jobs/view/senior-full-stack-engineer-%E2%80%93-react-typescript-python-snowflake-at-pacific-asia-tech-trade-inc-4499486669?position=49&pageNum=0&refId=QN3Gx40y%2FuV05Vq8n44SQA%3D%3D&trackingId=192CNv%2FltiazoPKbcjkqAw%3D%3D', '2 weeks ago', 'Live LinkedIn opportunity found: Senior Full-Stack Engineer – (React / TypeScript / Python / Snowflake) at Pacific Asia Tech Trade Inc in Greater Ahmedabad Area (search: \'sde\').', 0, '2026-12-27 05:13:07'),
(216, 1, 2, '4306112572', 'NodeJS Developer', 'GeekMindz Solutions LLP', 'Ahmedabad, Gujarat, India', 'LinkedIn Live', 'https://in.linkedin.com/jobs/view/nodejs-developer-at-geekmindz-solutions-llp-4306112572?position=50&pageNum=0&refId=QN3Gx40y%2FuV05Vq8n44SQA%3D%3D&trackingId=6K5XG9ADElLnTtfLw3hKEA%3D%3D', '1 year ago', 'Live LinkedIn opportunity found: NodeJS Developer at GeekMindz Solutions LLP in Ahmedabad, Gujarat, India (search: \'sde\').', 0, '2026-12-27 05:13:07'),
(217, 1, 2, '4482895548', 'Senior Software Engineer -  C# / .NET', 'Tech Holding', 'Ahmedabad, Gujarat, India', 'LinkedIn Live', 'https://in.linkedin.com/jobs/view/senior-software-engineer-c%23-net-at-tech-holding-4482895548?position=51&pageNum=0&refId=QN3Gx40y%2FuV05Vq8n44SQA%3D%3D&trackingId=AvM97Ge14jBgac8QUG1gUA%3D%3D', '1 month ago', 'Live LinkedIn opportunity found: Senior Software Engineer -  C# / .NET at Tech Holding in Ahmedabad, Gujarat, India (search: \'sde\').', 0, '2026-12-27 05:13:07'),
(218, 1, 2, '4500855815', 'AI ML Python Developer', 'Arrow Electronics', 'Ahmedabad, Gujarat, India', 'LinkedIn Live', 'https://in.linkedin.com/jobs/view/ai-ml-python-developer-at-arrow-electronics-4500855815?position=52&pageNum=0&refId=QN3Gx40y%2FuV05Vq8n44SQA%3D%3D&trackingId=vfEdTXkylxUKU6lVO0CAAw%3D%3D', '2 weeks ago', 'Live LinkedIn opportunity found: AI ML Python Developer at Arrow Electronics in Ahmedabad, Gujarat, India (search: \'sde\').', 0, '2026-12-27 05:13:07'),
(219, 1, 2, '4481509377', 'Senior Golang Developer', 'Metasphere', 'Greater Ahmedabad Area', 'LinkedIn Live', 'https://in.linkedin.com/jobs/view/senior-golang-developer-at-metasphere-4481509377?position=53&pageNum=0&refId=QN3Gx40y%2FuV05Vq8n44SQA%3D%3D&trackingId=vRXEOQS9Imk%2By3Mu2WN3gg%3D%3D', '2 months ago', 'Live LinkedIn opportunity found: Senior Golang Developer at Metasphere in Greater Ahmedabad Area (search: \'sde\').', 0, '2026-12-27 05:13:07'),
(220, 1, 2, '4502114627', 'Fullstack AI Developer / AI Fullstack Developer', 'Celebal Technologies', 'Ahmedabad, Gujarat, India', 'LinkedIn Live', 'https://in.linkedin.com/jobs/view/fullstack-ai-developer-ai-fullstack-developer-at-celebal-technologies-4502114627?position=54&pageNum=0&refId=QN3Gx40y%2FuV05Vq8n44SQA%3D%3D&trackingId=QEL%2FLKJVCNOsRnTW3hS7sQ%3D%3D', '1 week ago', 'Live LinkedIn opportunity found: Fullstack AI Developer / AI Fullstack Developer at Celebal Technologies in Ahmedabad, Gujarat, India (search: \'sde\').', 0, '2026-12-27 05:13:07'),
(221, 1, 2, '4423049016', 'Full Stack Developer', 'Aims Infosoft', 'Ahmedabad, Gujarat, India', 'LinkedIn Live', 'https://in.linkedin.com/jobs/view/full-stack-developer-at-aims-infosoft-4423049016?position=55&pageNum=0&refId=QN3Gx40y%2FuV05Vq8n44SQA%3D%3D&trackingId=WSJWoRbVeQI%2FdeBajK0t5A%3D%3D', '6 months ago', 'Live LinkedIn opportunity found: Full Stack Developer at Aims Infosoft in Ahmedabad, Gujarat, India (search: \'sde\').', 0, '2026-12-27 05:13:07'),
(222, 1, 2, '4490637650', 'Assistant Manager', 'Adani Group', 'Ahmedabad, Gujarat, India', 'LinkedIn Live', 'https://in.linkedin.com/jobs/view/assistant-manager-at-adani-group-4490637650?position=56&pageNum=0&refId=QN3Gx40y%2FuV05Vq8n44SQA%3D%3D&trackingId=iqRzXV%2FFoHAwGCMT5rIUpg%3D%3D', '2 weeks ago', 'Live LinkedIn opportunity found: Assistant Manager at Adani Group in Ahmedabad, Gujarat, India (search: \'sde\').', 0, '2026-12-27 05:13:07'),
(223, 1, 2, '4449097504', 'PHP Laravel Developer job Vacancies', 'ExcelPTP', 'Ahmedabad, Gujarat, India', 'LinkedIn Live', 'https://in.linkedin.com/jobs/view/php-laravel-developer-job-vacancies-at-excelptp-4449097504?position=57&pageNum=0&refId=QN3Gx40y%2FuV05Vq8n44SQA%3D%3D&trackingId=JWZybuBHtwtM0OHffYn3kA%3D%3D', '4 months ago', 'Live LinkedIn opportunity found: PHP Laravel Developer job Vacancies at ExcelPTP in Ahmedabad, Gujarat, India (search: \'sde\').', 0, '2026-12-27 05:13:07'),
(224, 1, 2, '4487459263', 'Principal Full Stack Engineer', 'Shipmnts.com', 'Ahmedabad, Gujarat, India', 'LinkedIn Live', 'https://in.linkedin.com/jobs/view/principal-full-stack-engineer-at-shipmnts-com-4487459263?position=58&pageNum=0&refId=QN3Gx40y%2FuV05Vq8n44SQA%3D%3D&trackingId=26wVOc4gbrl0V11whrYOYA%3D%3D', '1 month ago', 'Live LinkedIn opportunity found: Principal Full Stack Engineer at Shipmnts.com in Ahmedabad, Gujarat, India (search: \'sde\').', 0, '2026-12-27 05:13:07'),
(225, 1, 2, '4478695600', 'odoo developer', 'KanhaSoft', 'Ahmedabad, Gujarat, India', 'LinkedIn Live', 'https://in.linkedin.com/jobs/view/odoo-developer-at-kanhasoft-4478695600?position=59&pageNum=0&refId=QN3Gx40y%2FuV05Vq8n44SQA%3D%3D&trackingId=4YbW1jMkazt8pZjnAF9cOg%3D%3D', '2 months ago', 'Live LinkedIn opportunity found: odoo developer at KanhaSoft in Ahmedabad, Gujarat, India (search: \'sde\').', 0, '2026-12-27 05:13:07'),
(226, 1, 2, '4502511605', 'Application Developer-SAP ABAP HANA', 'IBM', 'Ahmedabad, Gujarat, India', 'LinkedIn Live', 'https://in.linkedin.com/jobs/view/application-developer-sap-abap-hana-at-ibm-4502511605?position=60&pageNum=0&refId=QN3Gx40y%2FuV05Vq8n44SQA%3D%3D&trackingId=6MYCf%2FMUvKdF4xJljly62Q%3D%3D', '1 week ago', 'Live LinkedIn opportunity found: Application Developer-SAP ABAP HANA at IBM in Ahmedabad, Gujarat, India (search: \'sde\').', 0, '2026-12-27 05:13:07'),
(287, 1, 2, '4504955932', 'ERPNext Developer', 'Technostacks', 'Ahmedabad, Gujarat, India', 'LinkedIn Live', 'https://in.linkedin.com/jobs/view/erpnext-developer-at-technostacks-4504955932?position=1&pageNum=7&refId=O6Gp%2BwtN%2Bpiw33UhfaqreA%3D%3D&trackingId=JtOHMMLSCuo5mf%2BgumZOtg%3D%3D', '2 days ago', 'Live LinkedIn opportunity found: ERPNext Developer at Technostacks in Ahmedabad, Gujarat, India (search: \'sde\').', 0, '2026-12-27 05:24:04'),
(288, 1, 2, '4504464674', 'Senior Python Engineer (PySpark & Azure) - Remote Work', 'BairesDev', 'Ahmedabad, Gujarat, India', 'LinkedIn Live', 'https://in.linkedin.com/jobs/view/senior-python-engineer-pyspark-azure-remote-work-at-bairesdev-4504464674?position=2&pageNum=7&refId=O6Gp%2BwtN%2Bpiw33UhfaqreA%3D%3D&trackingId=G2Bg8zEUCg%2BO5a%2FUq3jeWg%3D%3D', '4 days ago', 'Live LinkedIn opportunity found: Senior Python Engineer (PySpark & Azure) - Remote Work at BairesDev in Ahmedabad, Gujarat, India (search: \'sde\').', 0, '2026-12-27 05:24:04'),
(289, 1, 2, '4491745275', 'Laravel Developer', 'Aims Infosoft', 'Ahmedabad, Gujarat, India', 'LinkedIn Live', 'https://in.linkedin.com/jobs/view/laravel-developer-at-aims-infosoft-4491745275?position=3&pageNum=7&refId=O6Gp%2BwtN%2Bpiw33UhfaqreA%3D%3D&trackingId=6Jx73CWbriixKdOSSoRBFQ%3D%3D', '1 month ago', 'Live LinkedIn opportunity found: Laravel Developer at Aims Infosoft in Ahmedabad, Gujarat, India (search: \'sde\').', 0, '2026-12-27 05:24:04'),
(290, 1, 2, '4448361017', 'LLM Full Stack Engineer', 'Accenture in India', 'Ahmedabad, Gujarat, India', 'LinkedIn Live', 'https://in.linkedin.com/jobs/view/llm-full-stack-engineer-at-accenture-in-india-4448361017?position=4&pageNum=7&refId=O6Gp%2BwtN%2Bpiw33UhfaqreA%3D%3D&trackingId=UYeYSfkkgH24H6cqvdX1YQ%3D%3D', '3 months ago', 'Live LinkedIn opportunity found: LLM Full Stack Engineer at Accenture in India in Ahmedabad, Gujarat, India (search: \'sde\').', 0, '2026-12-27 05:24:04'),
(291, 1, 2, '4505946950', 'Senior Full Stack Developer', 'Weekday AI (YC W21)', 'Ahmedabad, Gujarat, India', 'LinkedIn Live', 'https://in.linkedin.com/jobs/view/senior-full-stack-developer-at-weekday-ai-yc-w21-4505946950?position=5&pageNum=7&refId=O6Gp%2BwtN%2Bpiw33UhfaqreA%3D%3D&trackingId=0N9H67A2Ns3nyTGpkP2lqA%3D%3D', '3 days ago', 'Live LinkedIn opportunity found: Senior Full Stack Developer at Weekday AI (YC W21) in Ahmedabad, Gujarat, India (search: \'sde\').', 0, '2026-12-27 05:24:04'),
(292, 1, 2, '4504451757', 'Python Engineer (PySpark & Azure) - Remote Work', 'BairesDev', 'Ahmedabad, Gujarat, India', 'LinkedIn Live', 'https://in.linkedin.com/jobs/view/python-engineer-pyspark-azure-remote-work-at-bairesdev-4504451757?position=6&pageNum=7&refId=O6Gp%2BwtN%2Bpiw33UhfaqreA%3D%3D&trackingId=ZUFx8lYycLHgjhLTYnW3nQ%3D%3D', '4 days ago', 'Live LinkedIn opportunity found: Python Engineer (PySpark & Azure) - Remote Work at BairesDev in Ahmedabad, Gujarat, India (search: \'sde\').', 0, '2026-12-27 05:24:04'),
(293, 1, 2, '4477394059', 'Assistant Manager-Technology', 'Adani Digital Labs', 'Ahmedabad, Gujarat, India', 'LinkedIn Live', 'https://in.linkedin.com/jobs/view/assistant-manager-technology-at-adani-digital-labs-4477394059?position=7&pageNum=7&refId=O6Gp%2BwtN%2Bpiw33UhfaqreA%3D%3D&trackingId=cZ9yfRnbeHwFiLKAW9lM8Q%3D%3D', '1 week ago', 'Live LinkedIn opportunity found: Assistant Manager-Technology at Adani Digital Labs in Ahmedabad, Gujarat, India (search: \'sde\').', 0, '2026-12-27 05:24:04'),
(294, 1, 2, '4496012878', 'PHP Developer', 'CMExpertise Infotech Pvt. Ltd.', 'Ahmedabad, Gujarat, India', 'LinkedIn Live', 'https://in.linkedin.com/jobs/view/php-developer-at-cmexpertise-infotech-pvt-ltd-4496012878?position=8&pageNum=7&refId=O6Gp%2BwtN%2Bpiw33UhfaqreA%3D%3D&trackingId=iTHrPEy5zTvbuf8YlDm1kg%3D%3D', '4 weeks ago', 'Live LinkedIn opportunity found: PHP Developer at CMExpertise Infotech Pvt. Ltd. in Ahmedabad, Gujarat, India (search: \'sde\').', 0, '2026-12-27 05:24:04'),
(295, 1, 2, '4449095630', 'Trainer – PHP MVC Developer (Laravel / Zend / CodeIgniter / Symfony)', 'ExcelPTP', 'Ahmedabad, Gujarat, India', 'LinkedIn Live', 'https://in.linkedin.com/jobs/view/trainer-%E2%80%93-php-mvc-developer-laravel-zend-codeigniter-symfony-at-excelptp-4449095630?position=9&pageNum=7&refId=O6Gp%2BwtN%2Bpiw33UhfaqreA%3D%3D&trackingId=t4yMVVGJUiAuzeOUTILXmg%3D%3D', '4 months ago', 'Live LinkedIn opportunity found: Trainer – PHP MVC Developer (Laravel / Zend / CodeIgniter / Symfony) at ExcelPTP in Ahmedabad, Gujarat, India (search: \'sde\').', 0, '2026-12-27 05:24:04'),
(296, 1, 2, '4477648715', 'Frontend Engineer (SDE 3)', 'KAI Nest', 'Greater Ahmedabad Area', 'LinkedIn Live', 'https://in.linkedin.com/jobs/view/frontend-engineer-sde-3-at-kai-nest-4477648715?position=10&pageNum=7&refId=O6Gp%2BwtN%2Bpiw33UhfaqreA%3D%3D&trackingId=gTARyz%2FMF00Dz6TEy31r5g%3D%3D', '2 months ago', 'Live LinkedIn opportunity found: Frontend Engineer (SDE 3) at KAI Nest in Greater Ahmedabad Area (search: \'sde\').', 0, '2026-12-27 05:24:04'),
(297, 1, 2, '4505166554', 'AI Engineer', 'Anblicks', 'Ahmedabad, Gujarat, India', 'LinkedIn Live', 'https://in.linkedin.com/jobs/view/ai-engineer-at-anblicks-4505166554?position=1&pageNum=10&refId=9iXvRZBvTeYORBCAMACn0g%3D%3D&trackingId=HwZLwHhDUtSb8yK9NerAWg%3D%3D', '4 days ago', 'Live LinkedIn opportunity found: AI Engineer at Anblicks in Ahmedabad, Gujarat, India (search: \'sde\').', 0, '2026-12-27 05:24:04'),
(298, 1, 2, '4471234127', 'React Developer', 'AI CERTs® - India', 'Gandhinagar, Gujarat, India', 'LinkedIn Live', 'https://in.linkedin.com/jobs/view/react-developer-at-ai-certs%C2%AE-india-4471234127?position=2&pageNum=10&refId=9iXvRZBvTeYORBCAMACn0g%3D%3D&trackingId=NMaQ58iux0PuqnB%2BEt9Dng%3D%3D', '2 months ago', 'Live LinkedIn opportunity found: React Developer at AI CERTs® - India in Gandhinagar, Gujarat, India (search: \'sde\').', 0, '2026-12-27 05:24:04'),
(299, 1, 2, '4503662729', 'AI Engineer II', 'Rekruton Global IT Services', 'Ahmedabad, Gujarat, India', 'LinkedIn Live', 'https://in.linkedin.com/jobs/view/ai-engineer-ii-at-rekruton-global-it-services-4503662729?position=3&pageNum=10&refId=9iXvRZBvTeYORBCAMACn0g%3D%3D&trackingId=6RVoovHHHxxB3YE13tKaHg%3D%3D', '5 days ago', 'Live LinkedIn opportunity found: AI Engineer II at Rekruton Global IT Services in Ahmedabad, Gujarat, India (search: \'sde\').', 0, '2026-12-27 05:24:04'),
(300, 1, 2, '4188353484', 'Python Lead', 'Armakuni', 'Ahmedabad, Gujarat, India', 'LinkedIn Live', 'https://in.linkedin.com/jobs/view/python-lead-at-armakuni-4188353484?position=4&pageNum=10&refId=9iXvRZBvTeYORBCAMACn0g%3D%3D&trackingId=KnGju5vkcve7xAFDreeCJw%3D%3D', '1 year ago', 'Live LinkedIn opportunity found: Python Lead at Armakuni in Ahmedabad, Gujarat, India (search: \'sde\').', 0, '2026-12-27 05:24:04'),
(301, 1, 2, '4482968229', 'Salesforce Developer', 'IDRMS Technologies Pvt Ltd', 'Ahmedabad, Gujarat, India', 'LinkedIn Live', 'https://in.linkedin.com/jobs/view/salesforce-developer-at-idrms-technologies-pvt-ltd-4482968229?position=5&pageNum=10&refId=9iXvRZBvTeYORBCAMACn0g%3D%3D&trackingId=zuUxtaXKIpLY2jPkAro9Dg%3D%3D', '2 months ago', 'Live LinkedIn opportunity found: Salesforce Developer at IDRMS Technologies Pvt Ltd in Ahmedabad, Gujarat, India (search: \'sde\').', 0, '2026-12-27 05:24:04');
INSERT INTO `agent_notifications` (`notification_id`, `user_id`, `rule_id`, `job_id`, `job_title`, `company_name`, `location`, `category_label`, `job_url`, `posted_text`, `message`, `is_read`, `created_at`) VALUES
(302, 1, 2, '4461995526', 'AI Product Engineer', 'gStride AI', 'Greater Ahmedabad Area', 'LinkedIn Live', 'https://in.linkedin.com/jobs/view/ai-product-engineer-at-gstride-ai-4461995526?position=6&pageNum=10&refId=9iXvRZBvTeYORBCAMACn0g%3D%3D&trackingId=e2CWiGgZ5I8IbPQxqhg4xQ%3D%3D', '3 months ago', 'Live LinkedIn opportunity found: AI Product Engineer at gStride AI in Greater Ahmedabad Area (search: \'sde\').', 0, '2026-12-27 05:24:04'),
(303, 1, 2, '4479503350', 'Sr. Salesforce Developer', 'Jerry Test Organization', 'Ahmedabad, Gujarat, India', 'LinkedIn Live', 'https://in.linkedin.com/jobs/view/sr-salesforce-developer-at-jerry-test-organization-4479503350?position=7&pageNum=10&refId=9iXvRZBvTeYORBCAMACn0g%3D%3D&trackingId=bw%2F3azXs6p2PKwJDpdwucg%3D%3D', '2 months ago', 'Live LinkedIn opportunity found: Sr. Salesforce Developer at Jerry Test Organization in Ahmedabad, Gujarat, India (search: \'sde\').', 0, '2026-12-27 05:24:04'),
(304, 1, 2, '4482458104', 'Lead Software Engineer -  C# / .NET', 'Tech Holding', 'Ahmedabad, Gujarat, India', 'LinkedIn Live', 'https://in.linkedin.com/jobs/view/lead-software-engineer-c%23-net-at-tech-holding-4482458104?position=8&pageNum=10&refId=9iXvRZBvTeYORBCAMACn0g%3D%3D&trackingId=IvuZ2hQOpMdWIwxQ%2Beei%2FA%3D%3D', '2 months ago', 'Live LinkedIn opportunity found: Lead Software Engineer -  C# / .NET at Tech Holding in Ahmedabad, Gujarat, India (search: \'sde\').', 0, '2026-12-27 05:24:04'),
(305, 1, 2, '4500669914', 'Junior Boomi Developer', 'Solvative', 'Ahmedabad, Gujarat, India', 'LinkedIn Live', 'https://in.linkedin.com/jobs/view/junior-boomi-developer-at-solvative-4500669914?position=9&pageNum=10&refId=9iXvRZBvTeYORBCAMACn0g%3D%3D&trackingId=22px8vUXXlqDk7QiSYVxCQ%3D%3D', '2 weeks ago', 'Live LinkedIn opportunity found: Junior Boomi Developer at Solvative in Ahmedabad, Gujarat, India (search: \'sde\').', 0, '2026-12-27 05:24:04'),
(306, 1, 2, '4366556536', 'Senior Power Platform Developer', 'Ansi ByteCode LLP', 'Ahmedabad, Gujarat, India', 'LinkedIn Live', 'https://in.linkedin.com/jobs/view/senior-power-platform-developer-at-ansi-bytecode-llp-4366556536?position=10&pageNum=10&refId=9iXvRZBvTeYORBCAMACn0g%3D%3D&trackingId=vnjm2T0sHM5Ugo2WW%2B8%2Fsg%3D%3D', '11 months ago', 'Live LinkedIn opportunity found: Senior Power Platform Developer at Ansi ByteCode LLP in Ahmedabad, Gujarat, India (search: \'sde\').', 0, '2026-12-27 05:24:04'),
(513, 1, 4, '4498685764', 'Senior Full-Stack Developer – Architecture & AI', 'Linearloop', 'Ahmedabad, Gujarat, India', 'LinkedIn Live', 'https://in.linkedin.com/jobs/view/senior-full-stack-developer-%E2%80%93-architecture-ai-at-linearloop-4498685764?position=12&pageNum=0&refId=uxBtdXgH%2F2fRP4q314klUw%3D%3D&trackingId=WOWpAC43Fv054UqtSQbIZw%3D%3D', '2 weeks ago', 'Live LinkedIn opportunity found: Senior Full-Stack Developer – Architecture & AI at Linearloop in Ahmedabad, Gujarat, India (search: \'full stack\').', 0, '2026-12-27 05:49:48'),
(517, 1, 4, '4499090952', 'Frontend Developer', 'Australian Premium Solar (India) Ltd.', 'Ahmedabad, Gujarat, India', 'LinkedIn Live', 'https://in.linkedin.com/jobs/view/frontend-developer-at-australian-premium-solar-india-ltd-4499090952?position=16&pageNum=0&refId=uxBtdXgH%2F2fRP4q314klUw%3D%3D&trackingId=4UKdgwlCcyuVRaJfC2XrSw%3D%3D', '2 weeks ago', 'Live LinkedIn opportunity found: Frontend Developer at Australian Premium Solar (India) Ltd. in Ahmedabad, Gujarat, India (search: \'full stack\').', 0, '2026-12-27 05:49:48'),
(530, 1, 4, '4497602693', 'Technical Lead- ROR/Python', 'Azilen Technologies', 'Ahmedabad, Gujarat, India', 'LinkedIn Live', 'https://in.linkedin.com/jobs/view/technical-lead-ror-python-at-azilen-technologies-4497602693?position=29&pageNum=0&refId=uxBtdXgH%2F2fRP4q314klUw%3D%3D&trackingId=XW22t8u1TPKrwnd9xBSyUA%3D%3D', '3 weeks ago', 'Live LinkedIn opportunity found: Technical Lead- ROR/Python at Azilen Technologies in Ahmedabad, Gujarat, India (search: \'full stack\').', 0, '2026-12-27 05:49:48'),
(531, 1, 4, '4502063162', 'IT & Digital Infrastructure Engineer – Full Stack & Automation', 'MICROFACTORY MANUFACTURING', 'Ahmedabad, Gujarat, India', 'LinkedIn Live', 'https://in.linkedin.com/jobs/view/it-digital-infrastructure-engineer-%E2%80%93-full-stack-automation-at-microfactory-manufacturing-4502063162?position=30&pageNum=0&refId=uxBtdXgH%2F2fRP4q314klUw%3D%3D&trackingId=d4yQIRI8ttIo45E834nx4w%3D%3D', '1 week ago', 'Live LinkedIn opportunity found: IT & Digital Infrastructure Engineer – Full Stack & Automation at MICROFACTORY MANUFACTURING in Ahmedabad, Gujarat, India (search: \'full stack\').', 0, '2026-12-27 05:49:48'),
(532, 1, 4, '4442077171', 'We\'re Hiring: Product Engineer', 'Linearloop', 'Ahmedabad, Gujarat, India', 'LinkedIn Live', 'https://in.linkedin.com/jobs/view/we-re-hiring-product-engineer-at-linearloop-4442077171?position=31&pageNum=0&refId=uxBtdXgH%2F2fRP4q314klUw%3D%3D&trackingId=gtx30phc1POYbLg6TKyErw%3D%3D', '5 months ago', 'Live LinkedIn opportunity found: We\'re Hiring: Product Engineer at Linearloop in Ahmedabad, Gujarat, India (search: \'full stack\').', 0, '2026-12-27 05:49:48'),
(533, 1, 4, '4410515429', 'AI Engineer', 'E2M', 'Ahmedabad, Gujarat, India', 'LinkedIn Live', 'https://in.linkedin.com/jobs/view/ai-engineer-at-e2m-4410515429?position=32&pageNum=0&refId=uxBtdXgH%2F2fRP4q314klUw%3D%3D&trackingId=6k0bAX5JaCjk1dH7XwVwPg%3D%3D', '7 months ago', 'Live LinkedIn opportunity found: AI Engineer at E2M in Ahmedabad, Gujarat, India (search: \'full stack\').', 0, '2026-12-27 05:49:48'),
(535, 1, 4, '4498306203', 'MERN Stack Developer Lead', 'Solvios', 'Ahmedabad, Gujarat, India', 'LinkedIn Live', 'https://in.linkedin.com/jobs/view/mern-stack-developer-lead-at-solvios-4498306203?position=34&pageNum=0&refId=uxBtdXgH%2F2fRP4q314klUw%3D%3D&trackingId=cuNUwlwdrPJ9zK%2BQRcJYyA%3D%3D', '2 weeks ago', 'Live LinkedIn opportunity found: MERN Stack Developer Lead at Solvios in Ahmedabad, Gujarat, India (search: \'full stack\').', 0, '2026-12-27 05:49:48'),
(537, 1, 4, '4504471654', 'Tech Lead', 'Rempact', 'Ahmedabad, Gujarat, India', 'LinkedIn Live', 'https://in.linkedin.com/jobs/view/tech-lead-at-rempact-4504471654?position=36&pageNum=0&refId=uxBtdXgH%2F2fRP4q314klUw%3D%3D&trackingId=FknMYcsFGuxVC7o92geylw%3D%3D', '4 days ago', 'Live LinkedIn opportunity found: Tech Lead at Rempact in Ahmedabad, Gujarat, India (search: \'full stack\').', 0, '2026-12-27 05:49:48'),
(541, 1, 4, '4442087247', 'Sr. MERN Stack Developer (Ahmedabad)', 'Praeclarum Tech', 'Ahmedabad, Gujarat, India', 'LinkedIn Live', 'https://in.linkedin.com/jobs/view/sr-mern-stack-developer-ahmedabad-at-praeclarum-tech-4442087247?position=40&pageNum=0&refId=uxBtdXgH%2F2fRP4q314klUw%3D%3D&trackingId=1qO0DQLrAW3drVfS6McB1w%3D%3D', '5 months ago', 'Live LinkedIn opportunity found: Sr. MERN Stack Developer (Ahmedabad) at Praeclarum Tech in Ahmedabad, Gujarat, India (search: \'full stack\').', 0, '2026-12-27 05:49:48'),
(542, 1, 4, '4492815098', 'Senior Software Engineer (AI & Cloud)', 'Techify Solutions Pvt Ltd', 'Ahmedabad, Gujarat, India', 'LinkedIn Live', 'https://in.linkedin.com/jobs/view/senior-software-engineer-ai-cloud-at-techify-solutions-pvt-ltd-4492815098?position=41&pageNum=0&refId=uxBtdXgH%2F2fRP4q314klUw%3D%3D&trackingId=iWo1txgJ75b4ASvxNDItJA%3D%3D', '1 month ago', 'Live LinkedIn opportunity found: Senior Software Engineer (AI & Cloud) at Techify Solutions Pvt Ltd in Ahmedabad, Gujarat, India (search: \'full stack\').', 0, '2026-12-27 05:49:48'),
(545, 1, 4, '4494513918', 'Principal Software Engineer / Solution Architect', 'ProductSquads', 'Ahmedabad, Gujarat, India', 'LinkedIn Live', 'https://in.linkedin.com/jobs/view/principal-software-engineer-solution-architect-at-productsquads-4494513918?position=44&pageNum=0&refId=uxBtdXgH%2F2fRP4q314klUw%3D%3D&trackingId=gny%2FXP1FkJx%2BVYafijyhIQ%3D%3D', '3 weeks ago', 'Live LinkedIn opportunity found: Principal Software Engineer / Solution Architect at ProductSquads in Ahmedabad, Gujarat, India (search: \'full stack\').', 0, '2026-12-27 05:49:48'),
(548, 1, 4, '4341544187', 'Lead Software Engineer (On-Site)', 'Tech Holding', 'Ahmedabad, Gujarat, India', 'LinkedIn Live', 'https://in.linkedin.com/jobs/view/lead-software-engineer-on-site-at-tech-holding-4341544187?position=47&pageNum=0&refId=uxBtdXgH%2F2fRP4q314klUw%3D%3D&trackingId=ZX7PRew2BhqygUlnUUKj2Q%3D%3D', '1 year ago', 'Live LinkedIn opportunity found: Lead Software Engineer (On-Site) at Tech Holding in Ahmedabad, Gujarat, India (search: \'full stack\').', 0, '2026-12-27 05:49:48'),
(549, 1, 4, '4488305379', 'WordPress Developer', 'NetFillip Technologies Private Limited', 'Ahmedabad, Gujarat, India', 'LinkedIn Live', 'https://in.linkedin.com/jobs/view/wordpress-developer-at-netfillip-technologies-private-limited-4488305379?position=48&pageNum=0&refId=uxBtdXgH%2F2fRP4q314klUw%3D%3D&trackingId=EKzvGK4vM7N6pQJuybkXKQ%3D%3D', '1 month ago', 'Live LinkedIn opportunity found: WordPress Developer at NetFillip Technologies Private Limited in Ahmedabad, Gujarat, India (search: \'full stack\').', 0, '2026-12-27 05:49:48'),
(550, 1, 4, '4438736124', 'Sr. MERN Stack Developer', 'TOPS Infosolutions Pvt. Ltd.', 'Ahmedabad, Gujarat, India', 'LinkedIn Live', 'https://in.linkedin.com/jobs/view/sr-mern-stack-developer-at-tops-infosolutions-pvt-ltd-4438736124?position=49&pageNum=0&refId=uxBtdXgH%2F2fRP4q314klUw%3D%3D&trackingId=SSXljHpQsUyTUqdudwRSfQ%3D%3D', '5 months ago', 'Live LinkedIn opportunity found: Sr. MERN Stack Developer at TOPS Infosolutions Pvt. Ltd. in Ahmedabad, Gujarat, India (search: \'full stack\').', 0, '2026-12-27 05:49:48'),
(551, 1, 4, '4405651760', 'AngularJS', 'ConceptServe Technologies', 'Ahmedabad, Gujarat, India', 'LinkedIn Live', 'https://in.linkedin.com/jobs/view/angularjs-at-conceptserve-technologies-4405651760?position=50&pageNum=0&refId=uxBtdXgH%2F2fRP4q314klUw%3D%3D&trackingId=B4lLTmHyzdp33Z%2FG3mBDdA%3D%3D', '8 months ago', 'Live LinkedIn opportunity found: AngularJS at ConceptServe Technologies in Ahmedabad, Gujarat, India (search: \'full stack\').', 0, '2026-12-27 05:49:48'),
(552, 1, 4, '4497427245', 'Principal Architect', 'ProductSquads', 'Ahmedabad, Gujarat, India', 'LinkedIn Live', 'https://in.linkedin.com/jobs/view/principal-architect-at-productsquads-4497427245?position=51&pageNum=0&refId=uxBtdXgH%2F2fRP4q314klUw%3D%3D&trackingId=merPxVziYfPnjuL3pvMQnQ%3D%3D', '2 weeks ago', 'Live LinkedIn opportunity found: Principal Architect at ProductSquads in Ahmedabad, Gujarat, India (search: \'full stack\').', 0, '2026-12-27 05:49:48'),
(553, 1, 4, '4497515240', 'Snowflake Engineer', 'Trading Technologies', 'Greater Ahmedabad Area', 'LinkedIn Live', 'https://in.linkedin.com/jobs/view/snowflake-engineer-at-trading-technologies-4497515240?position=52&pageNum=0&refId=uxBtdXgH%2F2fRP4q314klUw%3D%3D&trackingId=xQ7yVQXot80pkLbkaLFcbQ%3D%3D', '1 day ago', 'Live LinkedIn opportunity found: Snowflake Engineer at Trading Technologies in Greater Ahmedabad Area (search: \'full stack\').', 0, '2026-12-27 05:49:48'),
(556, 1, 4, '4497439088', 'Senior Application Software Engineer', 'Oracle', 'Ahmedabad, Gujarat, India', 'LinkedIn Live', 'https://in.linkedin.com/jobs/view/senior-application-software-engineer-at-oracle-4497439088?position=55&pageNum=0&refId=uxBtdXgH%2F2fRP4q314klUw%3D%3D&trackingId=oXZpYinpAUCHXu5pzdHTug%3D%3D', '2 weeks ago', 'Live LinkedIn opportunity found: Senior Application Software Engineer at Oracle in Ahmedabad, Gujarat, India (search: \'full stack\').', 0, '2026-12-27 05:49:48'),
(557, 1, 4, '4306123380', 'Simform Solutions - WordPress Developer - CMS (1-3 yrs)', 'Simform', 'Ahmedabad, Gujarat, India', 'LinkedIn Live', 'https://in.linkedin.com/jobs/view/simform-solutions-wordpress-developer-cms-1-3-yrs-at-simform-4306123380?position=56&pageNum=0&refId=uxBtdXgH%2F2fRP4q314klUw%3D%3D&trackingId=cP8KEhaTwsEXv8btWbLdiQ%3D%3D', '1 year ago', 'Live LinkedIn opportunity found: Simform Solutions - WordPress Developer - CMS (1-3 yrs) at Simform in Ahmedabad, Gujarat, India (search: \'full stack\').', 0, '2026-12-27 05:49:48'),
(560, 1, 4, '4496844408', 'Snowflake Engineer', 'Neurensic', 'Greater Ahmedabad Area', 'LinkedIn Live', 'https://in.linkedin.com/jobs/view/snowflake-engineer-at-neurensic-4496844408?position=59&pageNum=0&refId=uxBtdXgH%2F2fRP4q314klUw%3D%3D&trackingId=gHiBAgBcTBObZs6WRudhSQ%3D%3D', '2 weeks ago', 'Live LinkedIn opportunity found: Snowflake Engineer at Neurensic in Greater Ahmedabad Area (search: \'full stack\').', 0, '2026-12-27 05:49:48');

-- --------------------------------------------------------

--
-- Table structure for table `agent_rules`
--

CREATE TABLE `agent_rules` (
  `rule_id` int(11) NOT NULL,
  `user_id` int(11) NOT NULL,
  `role_title` varchar(180) NOT NULL,
  `area` varchar(180) DEFAULT '',
  `category` varchar(64) DEFAULT 'all',
  `interval_minutes` int(11) NOT NULL DEFAULT 60,
  `is_active` tinyint(1) DEFAULT 1,
  `last_run_at` datetime DEFAULT NULL,
  `next_run_at` datetime DEFAULT NULL,
  `last_found_count` int(11) DEFAULT 0,
  `created_at` timestamp NOT NULL DEFAULT current_timestamp(),
  `updated_at` timestamp NOT NULL DEFAULT current_timestamp() ON UPDATE current_timestamp()
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

--
-- Dumping data for table `agent_rules`
--

INSERT INTO `agent_rules` (`rule_id`, `user_id`, `role_title`, `area`, `category`, `interval_minutes`, `is_active`, `last_run_at`, `next_run_at`, `last_found_count`, `created_at`, `updated_at`) VALUES
(2, 1, 'sde', 'Ahmedabad, Gujarat, India', 'all', 60, 1, '2026-12-27 15:06:27', '2026-12-27 16:06:27', 0, '2026-12-27 04:03:01', '2026-12-27 09:36:27'),
(3, 1, 'ai intern', 'Ahmedabad, Gujarat, India', 'all', 60, 1, '2026-12-27 15:07:07', '2026-12-27 16:07:07', 0, '2026-12-27 05:48:17', '2026-12-27 09:37:07'),
(4, 1, 'full stack', 'Ahmedabad, Gujarat, India', 'all', 60, 1, '2026-12-27 15:07:54', '2026-12-27 16:07:54', 0, '2026-12-27 05:49:18', '2026-12-27 09:37:54');

-- --------------------------------------------------------

--
-- Table structure for table `agent_user_jobs`
--

CREATE TABLE `agent_user_jobs` (
  `user_id` int(11) NOT NULL,
  `job_id` varchar(50) NOT NULL,
  `rule_id` int(11) DEFAULT NULL,
  `job_title` varchar(255) NOT NULL,
  `search_keyword` varchar(180) NOT NULL,
  `company_name` varchar(255) DEFAULT '',
  `company_url` text DEFAULT NULL,
  `company_logo` text DEFAULT NULL,
  `location` varchar(255) DEFAULT '',
  `posted_date` date DEFAULT NULL,
  `posted_text` varchar(100) DEFAULT '',
  `job_url` text DEFAULT NULL,
  `found_at` timestamp NOT NULL DEFAULT current_timestamp(),
  `updated_at` timestamp NOT NULL DEFAULT current_timestamp() ON UPDATE current_timestamp()
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

--
-- Dumping data for table `agent_user_jobs`
--

INSERT INTO `agent_user_jobs` (`user_id`, `job_id`, `rule_id`, `job_title`, `search_keyword`, `company_name`, `company_url`, `company_logo`, `location`, `posted_date`, `posted_text`, `job_url`, `found_at`, `updated_at`) VALUES
(1, '4188353484', 2, 'Python Lead', 'sde', 'Armakuni', 'https://uk.linkedin.com/company/armakuni?trk=public_jobs_jserp-result_job-search-card-subtitle', 'https://media.licdn.com/dms/image/v2/D4D0BAQHAVkBy1FM9Mg/company-logo_100_100/B4DZuNgQ_DHwAQ-/0/1767605604842/armakuni_logo?e=2147483647&v=beta&t=y1n3WLFndbC1QSmiAUqCQd4prB8EhQJ7udj70KqPazY', 'Ahmedabad, Gujarat, India', '2025-03-21', '1 year ago', 'https://in.linkedin.com/jobs/view/python-lead-at-armakuni-4188353484?position=4&pageNum=10&refId=9iXvRZBvTeYORBCAMACn0g%3D%3D&trackingId=KnGju5vkcve7xAFDreeCJw%3D%3D', '2026-12-27 05:24:04', '2026-12-27 05:24:04'),
(1, '4217803475', 4, 'Fresher Php Developer', 'full stack', 'Pixlogix Infotech Pvt. Ltd.', 'https://in.linkedin.com/company/pixlogix?trk=public_jobs_jserp-result_job-search-card-subtitle', 'https://media.licdn.com/dms/image/v2/D4D0BAQGtdDmPqAOV3g/company-logo_100_100/company-logo_100_100/0/1713425737375/pixlogix_logo?e=2147483647&v=beta&t=NWROGcoLp6K4XV2YzflAxr1TzorCaw5T20xTNr3pcmU', 'Ahmedabad, Gujarat, India', '2025-04-29', '1 year ago', 'https://in.linkedin.com/jobs/view/fresher-php-developer-at-pixlogix-infotech-pvt-ltd-4217803475?position=35&pageNum=0&refId=RBQJcBduy0VssfmndXpl8g%3D%3D&trackingId=XtOjpSsiIQlcEOcAzRaWBg%3D%3D', '2026-12-27 04:34:59', '2026-12-27 09:37:54'),
(1, '4301772953', 2, 'Software Developer', 'sde', 'Blobstation', 'https://in.linkedin.com/company/blobstation?trk=public_jobs_jserp-result_job-search-card-subtitle', 'https://media.licdn.com/dms/image/v2/C4E0BAQGH2ti2UgIHHw/company-logo_100_100/company-logo_100_100/0/1630566450111/blobstation_logo?e=2147483647&v=beta&t=PQlxzBIo7GdhMQrv83AurFDlA3W-cc_Yu3am5_NrpEc', 'Daskroi, Gujarat, India', '2025-09-17', '1 year ago', 'https://in.linkedin.com/jobs/view/software-developer-at-blobstation-4301772953?position=45&pageNum=0&refId=8mdM2QZGmlZ3sUHnOk9N5w%3D%3D&trackingId=nVD3tjbMTH1NKwealOklsw%3D%3D', '2026-12-27 05:13:07', '2026-12-27 09:36:27'),
(1, '4304116522', 2, 'Software Developer (.NET Core)', 'sde', 'Blobstation', 'https://in.linkedin.com/company/blobstation?trk=public_jobs_jserp-result_job-search-card-subtitle', 'https://media.licdn.com/dms/image/v2/C4E0BAQGH2ti2UgIHHw/company-logo_100_100/company-logo_100_100/0/1630566450111/blobstation_logo?e=2147483647&v=beta&t=PQlxzBIo7GdhMQrv83AurFDlA3W-cc_Yu3am5_NrpEc', 'Daskroi, Gujarat, India', '2025-09-22', '1 year ago', 'https://in.linkedin.com/jobs/view/software%C2%A0developer-net-core-at-blobstation-4304116522?position=15&pageNum=0&refId=8mdM2QZGmlZ3sUHnOk9N5w%3D%3D&trackingId=b37f7lQaO9%2BCX1DwYcEILA%3D%3D', '2026-12-27 05:13:07', '2026-12-27 09:36:27'),
(1, '4306112572', 2, 'NodeJS Developer', 'sde', 'GeekMindz Solutions LLP', 'https://in.linkedin.com/company/geekmindz-solutions-llp?trk=public_jobs_jserp-result_job-search-card-subtitle', 'https://media.licdn.com/dms/image/v2/C510BAQGemN1un43U6A/company-logo_100_100/company-logo_100_100/0/1631428749087/geekmindz_solutions_llp_logo?e=2147483647&v=beta&t=HLXllCUfXbq20ObpnWJ9Z27soVYomcJvzcK4737iivw', 'Ahmedabad, Gujarat, India', '2025-09-30', '1 year ago', 'https://in.linkedin.com/jobs/view/nodejs-developer-at-geekmindz-solutions-llp-4306112572?position=50&pageNum=0&refId=8mdM2QZGmlZ3sUHnOk9N5w%3D%3D&trackingId=vKZFzzNYdinmyzqtp9JcjA%3D%3D', '2026-12-27 05:13:07', '2026-12-27 09:36:27'),
(1, '4306123380', 4, 'Simform Solutions - WordPress Developer - CMS (1-3 yrs)', 'full stack', 'Simform', 'https://www.linkedin.com/company/simform?trk=public_jobs_jserp-result_job-search-card-subtitle', 'https://media.licdn.com/dms/image/v2/D560BAQHRgBC07M1o_w/company-logo_100_100/B56ZgM0ybmHsAQ-/0/1752561822541/simform_logo?e=2147483647&v=beta&t=EBedI0xXO7YCwnHXPx3diOw2xT5orfJB5wTgreeR7rs', 'Ahmedabad, Gujarat, India', '2025-09-30', '1 year ago', 'https://in.linkedin.com/jobs/view/simform-solutions-wordpress-developer-cms-1-3-yrs-at-simform-4306123380?position=56&pageNum=0&refId=RBQJcBduy0VssfmndXpl8g%3D%3D&trackingId=mBsEIyqO9ESEvcpzbd0Irg%3D%3D', '2026-12-27 05:49:48', '2026-12-27 09:37:54'),
(1, '4306123400', 2, 'NodeJS Developer', 'sde', 'i2TECHS', 'https://www.linkedin.com/company/i2techs?trk=public_jobs_jserp-result_job-search-card-subtitle', 'https://media.licdn.com/dms/image/v2/C560BAQHPywS3m6AHAQ/company-logo_100_100/company-logo_100_100/0/1630647951278/i2techs_logo?e=2147483647&v=beta&t=tXwHOQuP6QRXFIIk16cNvJocDNNPb_QRZGqbQnCxu74', 'Ahmedabad, Gujarat, India', '2025-09-30', '1 year ago', 'https://in.linkedin.com/jobs/view/nodejs-developer-at-i2techs-4306123400?position=19&pageNum=0&refId=8mdM2QZGmlZ3sUHnOk9N5w%3D%3D&trackingId=YwHTkkyjJMuwtw6e2jvIXw%3D%3D', '2026-12-27 05:13:07', '2026-12-27 09:36:27'),
(1, '4306129248', 2, 'Flutter Developer', 'sde', 'Coreway Solution', 'https://in.linkedin.com/company/coreway-solution?trk=public_jobs_jserp-result_job-search-card-subtitle', 'https://media.licdn.com/dms/image/v2/D560BAQF7EPtOqGqetQ/company-logo_100_100/B56Z2bEJ1VHgAU-/0/1776423051215/coreway_solution_logo?e=2147483647&v=beta&t=rRCN-ZgGbb1XmSI7vUd1mC96Gu1Sn3FNXKsfZHCz-k4', 'Ahmedabad, Gujarat, India', '2025-09-30', '1 year ago', 'https://in.linkedin.com/jobs/view/flutter-developer-at-coreway-solution-4306129248?position=21&pageNum=0&refId=8mdM2QZGmlZ3sUHnOk9N5w%3D%3D&trackingId=AJhoUYrTrbUZcztb1SRGBg%3D%3D', '2026-12-27 05:13:07', '2026-12-27 09:36:27'),
(1, '4341544187', 4, 'Lead Software Engineer (On-Site)', 'full stack', 'Tech Holding', 'https://www.linkedin.com/company/techholding?trk=public_jobs_jserp-result_job-search-card-subtitle', 'https://media.licdn.com/dms/image/v2/D560BAQGl6wXW4W8LJg/company-logo_100_100/B56aD1hym8IEAI-/0/1790825671349/techholding_logo?e=2147483647&v=beta&t=6AT4cXDihm7X4FJepuTEGlNsXZ_Lu_3whI4Tkc-ZjT4', 'Ahmedabad, Gujarat, India', '2025-12-10', '1 year ago', 'https://in.linkedin.com/jobs/view/lead-software-engineer-on-site-at-tech-holding-4341544187?position=47&pageNum=0&refId=RBQJcBduy0VssfmndXpl8g%3D%3D&trackingId=t8Qcue%2FCsyeangqWpRCiVQ%3D%3D', '2026-12-27 05:49:48', '2026-12-27 09:37:54'),
(1, '4354499259', 4, 'Software Engineer/Sr. Software Engineer (.Net + React Full Stack Developer)', 'full stack', 'AaNeel', 'https://www.linkedin.com/company/aaneel-usa?trk=public_jobs_jserp-result_job-search-card-subtitle', 'https://media.licdn.com/dms/image/v2/C560BAQHsNS-vI8y_eA/company-logo_100_100/company-logo_100_100/0/1637242068779/aaneel_technology_solutions_logo?e=2147483647&v=beta&t=nNCYJOiaz8hAqVdmmALlVnFf2ervpeOkps8yzbona_c', 'Greater Ahmedabad Area', '2026-01-13', '11 months ago', 'https://in.linkedin.com/jobs/view/software-engineer-sr-software-engineer-net-%2B-react-full-stack-developer-at-aaneel-4354499259?position=9&pageNum=0&refId=RBQJcBduy0VssfmndXpl8g%3D%3D&trackingId=29VzkXxRwtlg4ytf2TDo5w%3D%3D', '2026-12-27 05:13:07', '2026-12-27 09:37:54'),
(1, '4366556536', 2, 'Senior Power Platform Developer', 'sde', 'Ansi ByteCode LLP', 'https://in.linkedin.com/company/ansi-bytecode-llp?trk=public_jobs_jserp-result_job-search-card-subtitle', 'https://media.licdn.com/dms/image/v2/C560BAQE_B0bpOpzWIA/company-logo_100_100/company-logo_100_100/0/1630607447354/ansi_bytecode_llp__logo?e=2147483647&v=beta&t=Fed569rdQBceRwtF4lpzaUvDQZi5PHZd5HQFPguaxBM', 'Ahmedabad, Gujarat, India', '2026-01-29', '11 months ago', 'https://in.linkedin.com/jobs/view/senior-power-platform-developer-at-ansi-bytecode-llp-4366556536?position=10&pageNum=10&refId=9iXvRZBvTeYORBCAMACn0g%3D%3D&trackingId=vnjm2T0sHM5Ugo2WW%2B8%2Fsg%3D%3D', '2026-12-27 05:24:04', '2026-12-27 05:24:04'),
(1, '4400164514', 4, 'Software Engineer – Full Stack Development – PHP', 'full stack', 'BrillBrains Technolabs', 'https://in.linkedin.com/company/brillbrains-technolabs?trk=public_jobs_jserp-result_job-search-card-subtitle', 'https://media.licdn.com/dms/image/v2/C4D0BAQHhGPIggYys5A/company-logo_100_100/company-logo_100_100/0/1631308579783?e=2147483647&v=beta&t=fLsmkVs4KKgFJtJKj1JJpPjqbW-4Eaerzm2TcxsX0AQ', 'Ahmedabad, Gujarat, India', '2026-04-16', '8 months ago', 'https://in.linkedin.com/jobs/view/software-engineer-%E2%80%93-full-stack-development-%E2%80%93-php-at-brillbrains-technolabs-4400164514?position=17&pageNum=0&refId=RBQJcBduy0VssfmndXpl8g%3D%3D&trackingId=HrcVLSF3AW5bBxtRW7OQtA%3D%3D', '2026-12-27 05:13:07', '2026-12-27 09:37:54'),
(1, '4400168457', 4, 'Software Engineer – Full Stack Development – .Net Core', 'full stack', 'BrillBrains Technolabs', 'https://in.linkedin.com/company/brillbrains-technolabs?trk=public_jobs_jserp-result_job-search-card-subtitle', 'https://media.licdn.com/dms/image/v2/C4D0BAQHhGPIggYys5A/company-logo_100_100/company-logo_100_100/0/1631308579783?e=2147483647&v=beta&t=fLsmkVs4KKgFJtJKj1JJpPjqbW-4Eaerzm2TcxsX0AQ', 'Ahmedabad, Gujarat, India', '2026-04-16', '8 months ago', 'https://in.linkedin.com/jobs/view/software-engineer-%E2%80%93-full-stack-development-%E2%80%93-net-core-at-brillbrains-technolabs-4400168457?position=28&pageNum=0&refId=RBQJcBduy0VssfmndXpl8g%3D%3D&trackingId=MRcaDNlqMH5IfHH9GLnt1A%3D%3D', '2026-12-27 05:13:07', '2026-12-27 09:37:54'),
(1, '4405643887', 4, 'Python', 'full stack', 'ConceptServe Technologies', 'https://in.linkedin.com/company/conceptserve-technologies?trk=public_jobs_jserp-result_job-search-card-subtitle', 'https://media.licdn.com/dms/image/v2/D4D0BAQEMM2DK1vnKOg/company-logo_100_100/company-logo_100_100/0/1694521581206/conceptserve_technologies_logo?e=2147483647&v=beta&t=I79QhJetfj3OaOmdcRcJ-OdHkagroqjLjmO6_Otr3UU', 'Ahmedabad, Gujarat, India', '2026-04-23', '8 months ago', 'https://in.linkedin.com/jobs/view/python-at-conceptserve-technologies-4405643887?position=26&pageNum=0&refId=RBQJcBduy0VssfmndXpl8g%3D%3D&trackingId=Z%2BkvtL5olv99n37TjbqwfQ%3D%3D', '2026-12-27 05:13:07', '2026-12-27 09:37:54'),
(1, '4405648878', 2, 'PHP Developer', 'sde intern', 'ConceptServe Technologies', 'https://in.linkedin.com/company/conceptserve-technologies?trk=public_jobs_jserp-result_job-search-card-subtitle', 'https://media.licdn.com/dms/image/v2/D4D0BAQEMM2DK1vnKOg/company-logo_100_100/company-logo_100_100/0/1694521581206/conceptserve_technologies_logo?e=2147483647&v=beta&t=I79QhJetfj3OaOmdcRcJ-OdHkagroqjLjmO6_Otr3UU', 'Ahmedabad, Gujarat, India', '2026-04-23', '8 months ago', 'https://in.linkedin.com/jobs/view/php-developer-at-conceptserve-technologies-4405648878?position=10&pageNum=0&refId=9pu2XiW%2BmIR5xXVPA9FeKw%3D%3D&trackingId=Zj12TyKEtPPlQff6k%2F9IEA%3D%3D', '2026-12-27 04:34:59', '2026-12-27 05:01:57'),
(1, '4405651759', 2, 'Java Developer', 'sde', 'ConceptServe Technologies', 'https://in.linkedin.com/company/conceptserve-technologies?trk=public_jobs_jserp-result_job-search-card-subtitle', 'https://media.licdn.com/dms/image/v2/D4D0BAQEMM2DK1vnKOg/company-logo_100_100/company-logo_100_100/0/1694521581206/conceptserve_technologies_logo?e=2147483647&v=beta&t=I79QhJetfj3OaOmdcRcJ-OdHkagroqjLjmO6_Otr3UU', 'Ahmedabad, Gujarat, India', '2026-04-23', '8 months ago', 'https://in.linkedin.com/jobs/view/java-developer-at-conceptserve-technologies-4405651759?position=10&pageNum=0&refId=8mdM2QZGmlZ3sUHnOk9N5w%3D%3D&trackingId=7OScrtI6c2Z1j30aZRjmvA%3D%3D', '2026-12-27 04:34:59', '2026-12-27 09:36:27'),
(1, '4405651760', 4, 'AngularJS', 'full stack', 'ConceptServe Technologies', 'https://in.linkedin.com/company/conceptserve-technologies?trk=public_jobs_jserp-result_job-search-card-subtitle', 'https://media.licdn.com/dms/image/v2/D4D0BAQEMM2DK1vnKOg/company-logo_100_100/company-logo_100_100/0/1694521581206/conceptserve_technologies_logo?e=2147483647&v=beta&t=I79QhJetfj3OaOmdcRcJ-OdHkagroqjLjmO6_Otr3UU', 'Ahmedabad, Gujarat, India', '2026-04-23', '8 months ago', 'https://in.linkedin.com/jobs/view/angularjs-at-conceptserve-technologies-4405651760?position=50&pageNum=0&refId=RBQJcBduy0VssfmndXpl8g%3D%3D&trackingId=e9G6Mh7%2B8FuTbgvtLZ0hkA%3D%3D', '2026-12-27 05:49:48', '2026-12-27 09:37:54'),
(1, '4405852803', 4, 'Senior .NET Developer', 'full stack', 'GSC Technolabs', 'https://in.linkedin.com/company/gsctechnolabs?trk=public_jobs_jserp-result_job-search-card-subtitle', 'https://media.licdn.com/dms/image/v2/D560BAQFbEvNTPoCIUA/company-logo_100_100/B56ZkUkPFfIAAU-/0/1756986669380/gsctechnolabs_logo?e=2147483647&v=beta&t=7lVpp6kTzUUz1QFP5rzgbczeS5NOqoGFNus6_W4_O7E', 'Ahmedabad, Gujarat, India', '2026-04-23', '8 months ago', 'https://in.linkedin.com/jobs/view/senior-net-developer-at-gsc-technolabs-4405852803?position=25&pageNum=0&refId=RBQJcBduy0VssfmndXpl8g%3D%3D&trackingId=6oHAZiO6kXQniJzrGYiyRA%3D%3D', '2026-12-27 05:13:07', '2026-12-27 09:37:54'),
(1, '4410039363', 3, 'Associate AI Engineer', 'ai intern', 'E2M', 'https://www.linkedin.com/company/e2m-solutions?trk=public_jobs_jserp-result_job-search-card-subtitle', 'https://media.licdn.com/dms/image/v2/D560BAQGsDaxHOnPbVg/company-logo_100_100/B56aEhpltcHEAQ-/0/1791565913182?e=2147483647&v=beta&t=rBu0oF8y9mfCicCRCWDNYKSrwAbArPP-9IwYtsL2Nog', 'Ahmedabad, Gujarat, India', '2026-05-04', '7 months ago', 'https://in.linkedin.com/jobs/view/associate-ai-engineer-at-e2m-4410039363?position=6&pageNum=0&refId=fCM03MOTFps6MsaiQIT8sA%3D%3D&trackingId=VV39bgOOQ5F0SXMkEdns6g%3D%3D', '2026-12-27 05:09:25', '2026-12-27 09:37:07'),
(1, '4410515429', 4, 'AI Engineer', 'full stack', 'E2M', 'https://www.linkedin.com/company/e2m-solutions?trk=public_jobs_jserp-result_job-search-card-subtitle', 'https://media.licdn.com/dms/image/v2/D560BAQGsDaxHOnPbVg/company-logo_100_100/B56aEhpltcHEAQ-/0/1791565913182?e=2147483647&v=beta&t=rBu0oF8y9mfCicCRCWDNYKSrwAbArPP-9IwYtsL2Nog', 'Ahmedabad, Gujarat, India', '2026-05-05', '7 months ago', 'https://in.linkedin.com/jobs/view/ai-engineer-at-e2m-4410515429?position=32&pageNum=0&refId=RBQJcBduy0VssfmndXpl8g%3D%3D&trackingId=hxjVRkcfYImrANdouKJGbA%3D%3D', '2026-12-27 05:49:48', '2026-12-27 09:37:54'),
(1, '4411183852', 4, 'MERN Stack Developer & Node.js Developer', 'full stack', 'Securis360 Inc.', 'https://www.linkedin.com/company/securis360?trk=public_jobs_jserp-result_job-search-card-subtitle', 'https://media.licdn.com/dms/image/v2/D4D0BAQEXqPYX9TwrlA/company-logo_100_100/company-logo_100_100/0/1726481197106/securis360_logo?e=2147483647&v=beta&t=uhsmcmAEUOhXECR3iN2ocYqCIYqRT9GXM2bj8QB4kvU', 'Ahmedabad, Gujarat, India', '2026-05-14', '7 months ago', 'https://in.linkedin.com/jobs/view/mern-stack-developer-node-js-developer-at-securis360-inc-4411183852?position=37&pageNum=0&refId=RBQJcBduy0VssfmndXpl8g%3D%3D&trackingId=jX%2BJaIJJdNEHqtbmAlp0cg%3D%3D', '2026-12-27 05:13:07', '2026-12-27 09:37:54'),
(1, '4412282335', 3, 'Sales Development Internship', 'ai intern', 'AI CERTs® - India', 'https://in.linkedin.com/company/aicerts-india?trk=public_jobs_jserp-result_job-search-card-subtitle', 'https://media.licdn.com/dms/image/v2/D560BAQGAGbkn4yyXXA/company-logo_100_100/B56ZmaVOVzIsAQ-/0/1759230879663/aicerts_india_logo?e=2147483647&v=beta&t=h35dT4b4RVx6dJis1vijgLTloIXHgfKg2ynHGIfZhEE', 'Gandhinagar, Gujarat, India', '2026-05-18', '7 months ago', 'https://in.linkedin.com/jobs/view/sales-development-internship%C2%A0-at-ai-certs%C2%AE-india-4412282335?position=12&pageNum=0&refId=fCM03MOTFps6MsaiQIT8sA%3D%3D&trackingId=HcVpGVnKfE%2FZKQ1RXWxXbQ%3D%3D', '2026-12-27 05:09:25', '2026-12-27 09:37:07'),
(1, '4422394473', 4, 'Full Stack Developer', 'full stack', 'E2M', 'https://www.linkedin.com/company/e2m-solutions?trk=public_jobs_jserp-result_job-search-card-subtitle', 'https://media.licdn.com/dms/image/v2/D560BAQGsDaxHOnPbVg/company-logo_100_100/B56aEhpltcHEAQ-/0/1791565913182?e=2147483647&v=beta&t=rBu0oF8y9mfCicCRCWDNYKSrwAbArPP-9IwYtsL2Nog', 'Ahmedabad, Gujarat, India', '2026-06-02', '6 months ago', 'https://in.linkedin.com/jobs/view/full-stack-developer-at-e2m-4422394473?position=2&pageNum=0&refId=RBQJcBduy0VssfmndXpl8g%3D%3D&trackingId=LCUXnMCD%2BJEmC7xBjEMLNQ%3D%3D', '2026-12-27 05:13:07', '2026-12-27 09:37:54'),
(1, '4423049016', 4, 'Full Stack Developer', 'full stack', 'Aims Infosoft', 'https://in.linkedin.com/company/aims-infosoft?trk=public_jobs_jserp-result_job-search-card-subtitle', 'https://media.licdn.com/dms/image/v2/C4D0BAQEILQKSd5qJpg/company-logo_100_100/company-logo_100_100/0/1651034520238/aims_infosoft_logo?e=2147483647&v=beta&t=P2GEmK-VI5CFOMlY5Z7sWuTvr-62UlaDsTVgZ0Xt0AU', 'Ahmedabad, Gujarat, India', '2026-06-03', '6 months ago', 'https://in.linkedin.com/jobs/view/full-stack-developer-at-aims-infosoft-4423049016?position=21&pageNum=0&refId=RBQJcBduy0VssfmndXpl8g%3D%3D&trackingId=X3zOYrXcE3zn3RSlFAyiuA%3D%3D', '2026-12-27 05:13:07', '2026-12-27 09:37:54'),
(1, '4426488834', 3, 'Digital Marketing Intern', 'ai intern', 'Wishtree Technologies', 'https://www.linkedin.com/company/wishtree-technologies?trk=public_jobs_jserp-result_job-search-card-subtitle', 'https://media.licdn.com/dms/image/v2/D4D0BAQEkUTFwkA1Zzw/company-logo_100_100/B4DZTvr7R7G4AY-/0/1739188057647/wishtree_technologies_logo?e=2147483647&v=beta&t=hIE6KBm5iiPVAuKWdhpp-x8Rvifn3JdAnqW-3moIzzs', 'Ahmedabad, Gujarat, India', '2026-06-16', '6 months ago', 'https://in.linkedin.com/jobs/view/digital-marketing-intern-at-wishtree-technologies-4426488834?position=9&pageNum=0&refId=fCM03MOTFps6MsaiQIT8sA%3D%3D&trackingId=h1x5hrrd7hpHEXQTrUZ1og%3D%3D', '2026-12-27 05:09:25', '2026-12-27 09:37:07'),
(1, '4431798452', 4, 'Senior Software Engineer (Microsoft Technologies+ AI)', 'full stack', 'Artic Consulting', 'https://www.linkedin.com/company/articconsulting?trk=public_jobs_jserp-result_job-search-card-subtitle', 'https://media.licdn.com/dms/image/v2/D4D0BAQF3k9e6_uRmxg/company-logo_100_100/B4DZzC1eAGKgAQ-/0/1772795322927/articconsulting_logo?e=2147483647&v=beta&t=lwHAufH8Ns38ZZjfxs7nNONJCzYxMKR3n38xykIxfL8', 'Ahmedabad, Gujarat, India', '2026-06-22', '6 months ago', 'https://in.linkedin.com/jobs/view/senior-software-engineer-microsoft-technologies%2B-ai-at-artic-consulting-4431798452?position=5&pageNum=0&refId=RBQJcBduy0VssfmndXpl8g%3D%3D&trackingId=AZi9bhBNFIWjAkM1teOxwA%3D%3D', '2026-12-27 05:13:07', '2026-12-27 09:37:54'),
(1, '4432582470', 2, 'Salesforce Intern (6-Month Internship with Job Opportunity)', 'sde intern', 'PeriScan – AI Business Card Scanner', 'https://www.linkedin.com/showcase/periscan/?trk=public_jobs_jserp-result_job-search-card-subtitle', 'https://media.licdn.com/dms/image/v2/D4D0BAQGQE7QjZZcdqg/company-logo_100_100/B4DZwzCr2aHEAU-/0/1770382868530?e=2147483647&v=beta&t=wzPzKfC7xPl6XtLUws2FxyYGo-OOX24SHidhrVZ2ERA', 'Ahmedabad, Gujarat, India', '2026-06-24', '6 months ago', 'https://in.linkedin.com/jobs/view/salesforce-intern-6-month-internship-with-job-opportunity-at-periscan-%E2%80%93-ai-business-card-scanner-4432582470?position=4&pageNum=0&refId=9pu2XiW%2BmIR5xXVPA9FeKw%3D%3D&trackingId=TjnKDS94j1EZbU5cyMOzlQ%3D%3D', '2026-12-27 04:34:59', '2026-12-27 05:01:57'),
(1, '4437871977', 2, 'PHP Developer Intern', 'sde intern', 'TMBS HR', 'https://in.linkedin.com/company/tmbs-hr?trk=public_jobs_jserp-result_job-search-card-subtitle', 'https://media.licdn.com/dms/image/v2/C560BAQEV3iA1-WTrWg/company-logo_100_100/company-logo_100_100/0/1637219592188?e=2147483647&v=beta&t=gKgE1o5-F-qrbzqgoyKbzIstXH7ktPn6Ei7A3cVJElg', 'Ahmedabad, Gujarat, India', '2026-07-07', '5 months ago', 'https://in.linkedin.com/jobs/view/php-developer-intern-at-tmbs-hr-4437871977?position=1&pageNum=0&refId=9pu2XiW%2BmIR5xXVPA9FeKw%3D%3D&trackingId=9cnwY%2BwwkaSv79s0Tv1vqg%3D%3D', '2026-12-27 04:34:59', '2026-12-27 05:01:57'),
(1, '4437892321', 2, 'App Developer', 'sde intern', 'TMBS HR', 'https://in.linkedin.com/company/tmbs-hr?trk=public_jobs_jserp-result_job-search-card-subtitle', 'https://media.licdn.com/dms/image/v2/C560BAQEV3iA1-WTrWg/company-logo_100_100/company-logo_100_100/0/1637219592188?e=2147483647&v=beta&t=gKgE1o5-F-qrbzqgoyKbzIstXH7ktPn6Ei7A3cVJElg', 'Ahmedabad, Gujarat, India', '2026-07-07', '5 months ago', 'https://in.linkedin.com/jobs/view/app-developer-at-tmbs-hr-4437892321?position=2&pageNum=0&refId=9pu2XiW%2BmIR5xXVPA9FeKw%3D%3D&trackingId=nF3FfaNYE%2BzTiERAvV%2B9bQ%3D%3D', '2026-12-27 04:34:59', '2026-12-27 05:01:57'),
(1, '4437933803', 4, 'Laravel PHP Developer', 'full stack', 'Weboon Technologies', 'https://in.linkedin.com/company/weboontechnologies?trk=public_jobs_jserp-result_job-search-card-subtitle', 'https://media.licdn.com/dms/image/v2/C4E0BAQHQqGQQkIq1DQ/company-logo_100_100/company-logo_100_100/0/1663831615035?e=2147483647&v=beta&t=TtyN_rE7kM3RBHnj3Y9Qt6eBSpbamIdmiAn2h-vYIHw', 'Ahmedabad, Gujarat, India', '2026-07-10', '5 months ago', 'https://in.linkedin.com/jobs/view/laravel-php-developer-at-weboon-technologies-4437933803?position=46&pageNum=0&refId=RBQJcBduy0VssfmndXpl8g%3D%3D&trackingId=OmWET1IiO7rWQBBTAfXlHg%3D%3D', '2026-12-27 05:13:07', '2026-12-27 09:37:54'),
(1, '4438736124', 4, 'Sr. MERN Stack Developer', 'full stack', 'TOPS Infosolutions Pvt. Ltd.', 'https://in.linkedin.com/company/tops-infosolutions?trk=public_jobs_jserp-result_job-search-card-subtitle', 'https://media.licdn.com/dms/image/v2/C4E0BAQGy-ZZRG08CBg/company-logo_100_100/company-logo_100_100/0/1631354225597?e=2147483647&v=beta&t=123gL3ut7N70mOMBnkKaYFgkdU0rUpKEl6-_4Hscs4M', 'Ahmedabad, Gujarat, India', '2026-07-16', '5 months ago', 'https://in.linkedin.com/jobs/view/sr-mern-stack-developer-at-tops-infosolutions-pvt-ltd-4438736124?position=49&pageNum=0&refId=RBQJcBduy0VssfmndXpl8g%3D%3D&trackingId=B7IfU9f9yfHemo2sHCkL2g%3D%3D', '2026-12-27 05:49:48', '2026-12-27 09:37:54'),
(1, '4439491152', 4, 'Fullstack Developer (React JS+ React Native)', 'full stack', 'Cognitionteam', 'https://www.linkedin.com/company/cognitionteam?trk=public_jobs_jserp-result_job-search-card-subtitle', 'https://media.licdn.com/dms/image/v2/C4E0BAQHnOS9EAttDQQ/company-logo_100_100/company-logo_100_100/0/1636983395255?e=2147483647&v=beta&t=DXfS-aCwTN66f-DnhuOUNaOf3DD70OdHfSyAl5n-Iu4', 'Greater Ahmedabad Area', '2026-07-13', '5 months ago', 'https://in.linkedin.com/jobs/view/fullstack-developer-react-js%2B-react-native-at-cognitionteam-4439491152?position=20&pageNum=0&refId=RBQJcBduy0VssfmndXpl8g%3D%3D&trackingId=Y8cwZVgQGItwf6ANASJBww%3D%3D', '2026-12-27 05:13:07', '2026-12-27 09:37:54'),
(1, '4441178832', 4, 'Fullstack Developer (.NET + Angular)', 'full stack', 'Cognitionteam', 'https://www.linkedin.com/company/cognitionteam?trk=public_jobs_jserp-result_job-search-card-subtitle', 'https://media.licdn.com/dms/image/v2/C4E0BAQHnOS9EAttDQQ/company-logo_100_100/company-logo_100_100/0/1636983395255?e=2147483647&v=beta&t=DXfS-aCwTN66f-DnhuOUNaOf3DD70OdHfSyAl5n-Iu4', 'Greater Ahmedabad Area', '2026-07-17', '5 months ago', 'https://in.linkedin.com/jobs/view/fullstack-developer-net-%2B-angular-at-cognitionteam-4441178832?position=1&pageNum=0&refId=RBQJcBduy0VssfmndXpl8g%3D%3D&trackingId=cGtg2UBjULPWkXNbOTIwfA%3D%3D', '2026-12-27 05:13:07', '2026-12-27 09:37:54'),
(1, '4441302432', 4, 'Sr. Python Developer', 'full stack', 'Simform', 'https://www.linkedin.com/company/simform?trk=public_jobs_jserp-result_job-search-card-subtitle', 'https://media.licdn.com/dms/image/v2/D560BAQHRgBC07M1o_w/company-logo_100_100/B56ZgM0ybmHsAQ-/0/1752561822541/simform_logo?e=2147483647&v=beta&t=EBedI0xXO7YCwnHXPx3diOw2xT5orfJB5wTgreeR7rs', 'Ahmedabad, Gujarat, India', '2026-06-22', '6 months ago', 'https://in.linkedin.com/jobs/view/sr-python-developer-at-simform-4441302432?position=54&pageNum=0&refId=RBQJcBduy0VssfmndXpl8g%3D%3D&trackingId=BCHl9omqs7MfpaYQH0jIjg%3D%3D', '2026-12-27 05:13:07', '2026-12-27 09:37:54'),
(1, '4442077171', 4, 'We\'re Hiring: Product Engineer', 'full stack', 'Linearloop', 'https://in.linkedin.com/company/linearloop?trk=public_jobs_jserp-result_job-search-card-subtitle', 'https://media.licdn.com/dms/image/v2/D4D0BAQFMsp7aFblaLA/company-logo_100_100/B4DZ6M16IvJUAI-/0/1780479402818/linearloop_logo?e=2147483647&v=beta&t=zsIpawlt5GdIhtC8mtyxE_YDg9Av5uFC4mYsw0kkPHs', 'Ahmedabad, Gujarat, India', '2026-07-20', '5 months ago', 'https://in.linkedin.com/jobs/view/we-re-hiring-product-engineer-at-linearloop-4442077171?position=31&pageNum=0&refId=RBQJcBduy0VssfmndXpl8g%3D%3D&trackingId=Ivul91EI%2Fsjnt40b954DmA%3D%3D', '2026-12-27 05:49:48', '2026-12-27 09:37:54'),
(1, '4442087247', 4, 'Sr. MERN Stack Developer (Ahmedabad)', 'full stack', 'Praeclarum Tech', 'https://in.linkedin.com/company/praeclarum-tech?trk=public_jobs_jserp-result_job-search-card-subtitle', 'https://media.licdn.com/dms/image/v2/D4D0BAQGQQwu9FgwySg/company-logo_100_100/company-logo_100_100/0/1693985473206/praeclarum_tech_logo?e=2147483647&v=beta&t=uqOBG6EP65pZLakLw2ybSbdJXzqlGsaHcG5AWe0d5Mk', 'Ahmedabad, Gujarat, India', '2026-07-20', '5 months ago', 'https://in.linkedin.com/jobs/view/sr-mern-stack-developer-ahmedabad-at-praeclarum-tech-4442087247?position=40&pageNum=0&refId=RBQJcBduy0VssfmndXpl8g%3D%3D&trackingId=YkCDdOQqL8q4ly27E3tM5A%3D%3D', '2026-12-27 05:49:48', '2026-12-27 09:37:54'),
(1, '4443764574', 4, 'Fresher PHP developer', 'full stack', 'Joykal Infotech', 'https://in.linkedin.com/company/joykal-infotech?trk=public_jobs_jserp-result_job-search-card-subtitle', 'https://media.licdn.com/dms/image/v2/C510BAQG3GFjXzFAsKA/company-logo_100_100/company-logo_100_100/0/1630591745187?e=2147483647&v=beta&t=SVeaqAuZOJYWXfVOG5dAZ6kHj89_uWfnY0A_IpS7q6M', 'Ahmedabad, Gujarat, India', '2026-07-22', '5 months ago', 'https://in.linkedin.com/jobs/view/fresher-php-developer-at-joykal-infotech-4443764574?position=58&pageNum=0&refId=RBQJcBduy0VssfmndXpl8g%3D%3D&trackingId=hyX9MCOD%2BsomT1zSEVV35Q%3D%3D', '2026-12-27 04:34:59', '2026-12-27 09:37:54'),
(1, '4443990277', 4, '.NET Developer', 'full stack', 'Techies Institute', 'https://in.linkedin.com/school/techies-institute/?trk=public_jobs_jserp-result_job-search-card-subtitle', 'https://media.licdn.com/dms/image/v2/C4E0BAQHdIWfo19qwdw/company-logo_100_100/company-logo_100_100/0/1631358251778?e=2147483647&v=beta&t=mfnhz_jGebgiBn37XBMv-YMH_isBVGJB39E7zKVYyPQ', 'Ahmedabad, Gujarat, India', '2026-07-22', '5 months ago', 'https://in.linkedin.com/jobs/view/net-developer-at-techies-institute-4443990277?position=38&pageNum=0&refId=RBQJcBduy0VssfmndXpl8g%3D%3D&trackingId=V4QakVEkkg%2BC2itKn1GREA%3D%3D', '2026-12-27 05:13:07', '2026-12-27 09:37:54'),
(1, '4444262929', 3, 'Software Development Engineer (SDE) Intern - ClockFlex', 'ai intern', 'SaaSFlex', 'https://in.linkedin.com/company/saasflex?trk=public_jobs_jserp-result_job-search-card-subtitle', 'https://media.licdn.com/dms/image/v2/D4D0BAQHJwP2ABqpPwg/company-logo_100_100/B4DZmbNHk9GsAY-/0/1759245532627/saasflex_logo?e=2147483647&v=beta&t=fNYTiwJ9vvEl1MTOzmaGmN-eHid_W_0mkGKGLPPchwo', 'Greater Ahmedabad Area', '2026-07-23', '5 months ago', 'https://in.linkedin.com/jobs/view/software-development-engineer-sde-intern-clockflex-at-saasflex-4444262929?position=14&pageNum=0&refId=vEV%2B4Bq01dbH7o7If4boqw%3D%3D&trackingId=xyFZKVvJTiDTnWioWCI5iA%3D%3D', '2026-12-27 04:34:59', '2026-12-27 05:48:38'),
(1, '4447809355', 4, 'Software Engineer (.NET + AI)', 'full stack', 'Artic Consulting', 'https://www.linkedin.com/company/articconsulting?trk=public_jobs_jserp-result_job-search-card-subtitle', 'https://media.licdn.com/dms/image/v2/D4D0BAQF3k9e6_uRmxg/company-logo_100_100/B4DZzC1eAGKgAQ-/0/1772795322927/articconsulting_logo?e=2147483647&v=beta&t=lwHAufH8Ns38ZZjfxs7nNONJCzYxMKR3n38xykIxfL8', 'Ahmedabad, Gujarat, India', '2026-08-01', '4 months ago', 'https://in.linkedin.com/jobs/view/software-engineer-net-%2B-ai-at-artic-consulting-4447809355?position=19&pageNum=0&refId=RBQJcBduy0VssfmndXpl8g%3D%3D&trackingId=BM380NU5dbvnkRgXzRe%2BEg%3D%3D', '2026-12-27 05:13:07', '2026-12-27 09:37:54'),
(1, '4448359757', 2, 'Custom Software Engineer', 'sde', 'Accenture in India', 'https://in.linkedin.com/company/accentureindia?trk=public_jobs_jserp-result_job-search-card-subtitle', 'https://media.licdn.com/dms/image/v2/D4E0BAQHYzTce8ZeOzw/company-logo_100_100/B4EZ6lVj6oIoAI-/0/1780890353567/accentureindia_logo?e=2147483647&v=beta&t=T2r8DkPeHi6tI93SETxNPqWS7hi49loVGQoddn575rw', 'Ahmedabad, Gujarat, India', '2026-09-25', '3 months ago', 'https://in.linkedin.com/jobs/view/custom-software-engineer-at-accenture-in-india-4448359757?position=36&pageNum=0&refId=8mdM2QZGmlZ3sUHnOk9N5w%3D%3D&trackingId=t0Hg2Mx%2FfYNWBF2upBhEfw%3D%3D', '2026-12-27 05:13:07', '2026-12-27 09:36:27'),
(1, '4448361017', 2, 'LLM Full Stack Engineer', 'sde', 'Accenture in India', 'https://in.linkedin.com/company/accentureindia?trk=public_jobs_jserp-result_job-search-card-subtitle', 'https://media.licdn.com/dms/image/v2/D4E0BAQHYzTce8ZeOzw/company-logo_100_100/B4EZ6lVj6oIoAI-/0/1780890353567/accentureindia_logo?e=2147483647&v=beta&t=T2r8DkPeHi6tI93SETxNPqWS7hi49loVGQoddn575rw', 'Ahmedabad, Gujarat, India', '2026-09-25', '3 months ago', 'https://in.linkedin.com/jobs/view/llm-full-stack-engineer-at-accenture-in-india-4448361017?position=4&pageNum=7&refId=O6Gp%2BwtN%2Bpiw33UhfaqreA%3D%3D&trackingId=UYeYSfkkgH24H6cqvdX1YQ%3D%3D', '2026-12-27 05:24:04', '2026-12-27 05:24:04'),
(1, '4449095630', 2, 'Trainer – PHP MVC Developer (Laravel / Zend / CodeIgniter / Symfony)', 'sde', 'ExcelPTP', 'https://in.linkedin.com/company/excelptp--it-training-in-india?trk=public_jobs_jserp-result_job-search-card-subtitle', 'https://media.licdn.com/dms/image/v2/D560BAQFmLE8e7zv-mg/company-logo_100_100/B56Zrex7f5LsAQ-/0/1764674222747/excelptp__it_training_in_india_logo?e=2147483647&v=beta&t=Ln2KjeRrasq8duAlbwByGJAmc4WjSAbunqOrfgkw5fw', 'Ahmedabad, Gujarat, India', '2026-08-04', '4 months ago', 'https://in.linkedin.com/jobs/view/trainer-%E2%80%93-php-mvc-developer-laravel-zend-codeigniter-symfony-at-excelptp-4449095630?position=9&pageNum=7&refId=O6Gp%2BwtN%2Bpiw33UhfaqreA%3D%3D&trackingId=t4yMVVGJUiAuzeOUTILXmg%3D%3D', '2026-12-27 05:24:04', '2026-12-27 05:24:04'),
(1, '4449097504', 4, 'PHP Laravel Developer job Vacancies', 'full stack', 'ExcelPTP', 'https://in.linkedin.com/company/excelptp--it-training-in-india?trk=public_jobs_jserp-result_job-search-card-subtitle', 'https://media.licdn.com/dms/image/v2/D560BAQFmLE8e7zv-mg/company-logo_100_100/B56Zrex7f5LsAQ-/0/1764674222747/excelptp__it_training_in_india_logo?e=2147483647&v=beta&t=Ln2KjeRrasq8duAlbwByGJAmc4WjSAbunqOrfgkw5fw', 'Ahmedabad, Gujarat, India', '2026-08-04', '4 months ago', 'https://in.linkedin.com/jobs/view/php-laravel-developer-job-vacancies-at-excelptp-4449097504?position=53&pageNum=0&refId=RBQJcBduy0VssfmndXpl8g%3D%3D&trackingId=pRjQO8apJ0%2BEBVNnuw1BfA%3D%3D', '2026-12-27 05:13:07', '2026-12-27 09:37:54'),
(1, '4461995526', 2, 'AI Product Engineer', 'sde', 'gStride AI', 'https://www.linkedin.com/company/gstrideai?trk=public_jobs_jserp-result_job-search-card-subtitle', 'https://media.licdn.com/dms/image/v2/D4D0BAQF3suQWVltbHw/company-logo_100_100/B4DZ3XwYvIG8AU-/0/1777441280772?e=2147483647&v=beta&t=QanZhE88h9hlFXSzkFqNyz49FTtcf7ZIcQhfNWnP2tg', 'Greater Ahmedabad Area', '2026-09-04', '3 months ago', 'https://in.linkedin.com/jobs/view/ai-product-engineer-at-gstride-ai-4461995526?position=6&pageNum=10&refId=9iXvRZBvTeYORBCAMACn0g%3D%3D&trackingId=e2CWiGgZ5I8IbPQxqhg4xQ%3D%3D', '2026-12-27 05:24:04', '2026-12-27 05:24:04'),
(1, '4469179012', 3, 'Junior AI Engineer', 'ai intern', 'WonderBotz', 'https://www.linkedin.com/company/wonderbotz?trk=public_jobs_jserp-result_job-search-card-subtitle', 'https://media.licdn.com/dms/image/v2/D4D0BAQG-sM3rxUAxsg/company-logo_100_100/company-logo_100_100/0/1713869906965/wonderbotz_logo?e=2147483647&v=beta&t=TBdQ0D4vzAaNKYS6hCuZZJiBqR9Oc-_ajj--tnCuYsE', 'Ahmedabad, Gujarat, India', '2026-09-18', '3 months ago', 'https://in.linkedin.com/jobs/view/junior-ai-engineer-at-wonderbotz-4469179012?position=3&pageNum=0&refId=fCM03MOTFps6MsaiQIT8sA%3D%3D&trackingId=wVF4S8%2FBzxmZwBGLaMjIEQ%3D%3D', '2026-12-27 05:09:25', '2026-12-27 09:37:07'),
(1, '4471234127', 2, 'React Developer', 'sde', 'AI CERTs® - India', 'https://in.linkedin.com/company/aicerts-india?trk=public_jobs_jserp-result_job-search-card-subtitle', 'https://media.licdn.com/dms/image/v2/D560BAQGAGbkn4yyXXA/company-logo_100_100/B56ZmaVOVzIsAQ-/0/1759230879663/aicerts_india_logo?e=2147483647&v=beta&t=h35dT4b4RVx6dJis1vijgLTloIXHgfKg2ynHGIfZhEE', 'Gandhinagar, Gujarat, India', '2026-09-28', '2 months ago', 'https://in.linkedin.com/jobs/view/react-developer-at-ai-certs%C2%AE-india-4471234127?position=2&pageNum=10&refId=9iXvRZBvTeYORBCAMACn0g%3D%3D&trackingId=NMaQ58iux0PuqnB%2BEt9Dng%3D%3D', '2026-12-27 05:24:04', '2026-12-27 05:24:04'),
(1, '4475052761', 2, 'Interesting Job Opportunity: IndiaNIC Infotech - Server Side Developer - .Net', 'sde', 'IndiaNIC Infotech Limited', 'https://in.linkedin.com/company/indianic?trk=public_jobs_jserp-result_job-search-card-subtitle', 'https://media.licdn.com/dms/image/v2/C560BAQGkAKzDIE5A2A/company-logo_100_100/company-logo_100_100/0/1631376167992?e=2147483647&v=beta&t=gP2SvQ86YxWlxDZH_wRnuioXjuQCkze_8e81-8JXurI', 'Ahmedabad, Gujarat, India', '2026-10-03', '2 months ago', 'https://in.linkedin.com/jobs/view/interesting-job-opportunity-indianic-infotech-server-side-developer-net-at-indianic-infotech-limited-4475052761?position=17&pageNum=0&refId=8mdM2QZGmlZ3sUHnOk9N5w%3D%3D&trackingId=2hd0X8KBNBAhXkqQffKJtg%3D%3D', '2026-12-27 05:13:07', '2026-12-27 09:36:27'),
(1, '4475499176', 3, 'Business Development Executive (BDE) Intern', 'ai intern', 'SNB Innovations', 'https://in.linkedin.com/company/snb-innovations?trk=public_jobs_jserp-result_job-search-card-subtitle', 'https://media.licdn.com/dms/image/v2/D4D0BAQGC0Rm8-GhqWw/company-logo_100_100/B4DZZX1S8bGwAQ-/0/1745230311780/snb_innovations_logo?e=2147483647&v=beta&t=HuHiMeIN2q8tVvD7XHGvGC85oImuIkARJ91C9EkkSCs', 'Ahmedabad, Gujarat, India', '2026-10-07', '2 months ago', 'https://in.linkedin.com/jobs/view/business-development-executive-bde-intern-at-snb-innovations-4475499176?position=13&pageNum=0&refId=vEV%2B4Bq01dbH7o7If4boqw%3D%3D&trackingId=KJ6zhqiv19LBGY07QUsD3A%3D%3D', '2026-12-27 05:09:25', '2026-12-27 05:48:38'),
(1, '4477394059', 2, 'Assistant Manager-Technology', 'sde', 'Adani Digital Labs', 'https://in.linkedin.com/company/adani-digital-labs?trk=public_jobs_jserp-result_job-search-card-subtitle', 'https://media.licdn.com/dms/image/v2/D560BAQE0nm9n4KJjHQ/company-logo_100_100/company-logo_100_100/0/1736835251109?e=2147483647&v=beta&t=F2Zvsdo7LVutowE3DLcP34lA8fmHzKTG_ZYPPRfaYM4', 'Ahmedabad, Gujarat, India', '2026-12-19', '1 week ago', 'https://in.linkedin.com/jobs/view/assistant-manager-technology-at-adani-digital-labs-4477394059?position=7&pageNum=7&refId=O6Gp%2BwtN%2Bpiw33UhfaqreA%3D%3D&trackingId=cZ9yfRnbeHwFiLKAW9lM8Q%3D%3D', '2026-12-27 05:24:04', '2026-12-27 05:24:04'),
(1, '4477648715', 2, 'Frontend Engineer (SDE 3)', 'sde', 'KAI Nest', 'https://in.linkedin.com/company/kai-nest?trk=public_jobs_jserp-result_job-search-card-subtitle', 'https://media.licdn.com/dms/image/v2/D560BAQHmxmMNz2SMhA/company-logo_100_100/company-logo_100_100/0/1733547934919/kai_nest_logo?e=2147483647&v=beta&t=Gc1qcJy-8RFaGOqcU84u0zhWmbxzVv896jBnYNOF7GE', 'Greater Ahmedabad Area', '2026-10-09', '2 months ago', 'https://in.linkedin.com/jobs/view/frontend-engineer-sde-3-at-kai-nest-4477648715?position=10&pageNum=7&refId=O6Gp%2BwtN%2Bpiw33UhfaqreA%3D%3D&trackingId=gTARyz%2FMF00Dz6TEy31r5g%3D%3D', '2026-12-27 05:24:04', '2026-12-27 05:24:04'),
(1, '4477661402', 3, 'Content & Social Media Intern', 'ai intern', 'KAI Nest', 'https://in.linkedin.com/company/kai-nest?trk=public_jobs_jserp-result_job-search-card-subtitle', 'https://media.licdn.com/dms/image/v2/D560BAQHmxmMNz2SMhA/company-logo_100_100/company-logo_100_100/0/1733547934919/kai_nest_logo?e=2147483647&v=beta&t=Gc1qcJy-8RFaGOqcU84u0zhWmbxzVv896jBnYNOF7GE', 'Greater Ahmedabad Area', '2026-10-09', '2 months ago', 'https://in.linkedin.com/jobs/view/content-social-media-intern-at-kai-nest-4477661402?position=7&pageNum=0&refId=fCM03MOTFps6MsaiQIT8sA%3D%3D&trackingId=UYyxeSddLY4JJbpS6CNYWQ%3D%3D', '2026-12-27 05:09:25', '2026-12-27 09:37:07'),
(1, '4478085342', 4, 'Senior Software Engineer - Full Stack', 'full stack', 'Codal', 'https://www.linkedin.com/company/gocodal?trk=public_jobs_jserp-result_job-search-card-subtitle', 'https://media.licdn.com/dms/image/v2/D4E0BAQFHcerV9rJL6g/company-logo_100_100/B4EZo2ouLwIIAQ-/0/1761853236307/gocodal_logo?e=2147483647&v=beta&t=w4tXTbGyp9STITu4dkwDBitYo46jPnGxTYLZ4YB9bEs', 'Ahmedabad, Gujarat, India', '2026-11-02', '1 month ago', 'https://in.linkedin.com/jobs/view/senior-software-engineer-full-stack-at-codal-4478085342?position=6&pageNum=0&refId=RBQJcBduy0VssfmndXpl8g%3D%3D&trackingId=eUtfrK6OIJD9KvOzP93saQ%3D%3D', '2026-12-27 05:13:07', '2026-12-27 09:37:54'),
(1, '4478695600', 2, 'odoo developer', 'sde', 'KanhaSoft', 'https://in.linkedin.com/company/kanhasoft?trk=public_jobs_jserp-result_job-search-card-subtitle', 'https://media.licdn.com/dms/image/v2/C4E0BAQGYM3ekTcIZsQ/company-logo_100_100/company-logo_100_100/0/1631347020520?e=2147483647&v=beta&t=1saT1P66Am6LI9pj1YQMz-nRMKij_jLe98iYz9BsVlM', 'Ahmedabad, Gujarat, India', '2026-10-20', '2 months ago', 'https://in.linkedin.com/jobs/view/odoo-developer-at-kanhasoft-4478695600?position=59&pageNum=0&refId=8mdM2QZGmlZ3sUHnOk9N5w%3D%3D&trackingId=kNO6ioff%2BtrwKXYoSCMybA%3D%3D', '2026-12-27 05:13:07', '2026-12-27 09:36:27'),
(1, '4479503350', 2, 'Sr. Salesforce Developer', 'sde', 'Jerry Test Organization', 'https://www.linkedin.com/company/jerry-test-organization?trk=public_jobs_jserp-result_job-search-card-subtitle', 'https://static.licdn.com/aero-v1/sc/h/6puxblwmhnodu6fjircz4dn4h', 'Ahmedabad, Gujarat, India', '2026-10-14', '2 months ago', 'https://in.linkedin.com/jobs/view/sr-salesforce-developer-at-jerry-test-organization-4479503350?position=7&pageNum=10&refId=9iXvRZBvTeYORBCAMACn0g%3D%3D&trackingId=bw%2F3azXs6p2PKwJDpdwucg%3D%3D', '2026-12-27 05:24:04', '2026-12-27 05:24:04'),
(1, '4480650316', 4, 'Jr. Full Stack Laravel Developer', 'full stack', 'Webito', 'https://www.linkedin.com/company/webito-ai?trk=public_jobs_jserp-result_job-search-card-subtitle', 'https://media.licdn.com/dms/image/v2/C4D0BAQGDmajhj4X2Ww/company-logo_100_100/company-logo_100_100/0/1630541253299?e=2147483647&v=beta&t=5JSoW-jbMBaiChJc11EmeujMd9K1Qw2ArS4UNStR_Tg', 'Ahmedabad, Gujarat, India', '2026-10-23', '2 months ago', 'https://in.linkedin.com/jobs/view/jr-full-stack-laravel-developer-at-webito-4480650316?position=3&pageNum=0&refId=RBQJcBduy0VssfmndXpl8g%3D%3D&trackingId=W%2FjGW%2FznuG01z1KSF73TsA%3D%3D', '2026-12-27 05:13:07', '2026-12-27 09:37:54'),
(1, '4481305947', 4, 'Software Engineer', 'full stack', 'Otelier', 'https://www.linkedin.com/company/oteliersoftware?trk=public_jobs_jserp-result_job-search-card-subtitle', 'https://media.licdn.com/dms/image/v2/D560BAQEMmCWSKWykUA/company-logo_100_100/company-logo_100_100/0/1708915992255/oteliersoftware_logo?e=2147483647&v=beta&t=Qor6xFypwwYz9Oa3mhKSPALucW59xwbLIpl6kg9fX8U', 'Ahmedabad, Gujarat, India', '2026-10-22', '2 months ago', 'https://in.linkedin.com/jobs/view/software-engineer-at-otelier-4481305947?position=45&pageNum=0&refId=RBQJcBduy0VssfmndXpl8g%3D%3D&trackingId=nlHJDatyJxG4u2mhcnXKUw%3D%3D', '2026-12-27 05:13:07', '2026-12-27 09:37:54'),
(1, '4481509377', 2, 'Senior Golang Developer', 'sde', 'Metasphere', 'https://www.linkedin.com/company/msphere-io?trk=public_jobs_jserp-result_job-search-card-subtitle', 'https://media.licdn.com/dms/image/v2/D4D0BAQF8FyN6LHL6Zg/company-logo_100_100/B4DZ_8uTfjJsAI-/0/1786651424949/msphere_io_logo?e=2147483647&v=beta&t=Txo1wnNq_-llL4he7r838oWr1pOtrbYA8NJiCb6ebX8', 'Greater Ahmedabad Area', '2026-10-20', '2 months ago', 'https://in.linkedin.com/jobs/view/senior-golang-developer-at-metasphere-4481509377?position=53&pageNum=0&refId=8mdM2QZGmlZ3sUHnOk9N5w%3D%3D&trackingId=DAxoIBcf8fYjnOWsWjt%2BdQ%3D%3D', '2026-12-27 05:13:07', '2026-12-27 09:36:27'),
(1, '4482458104', 2, 'Lead Software Engineer -  C# / .NET', 'sde', 'Tech Holding', 'https://www.linkedin.com/company/techholding?trk=public_jobs_jserp-result_job-search-card-subtitle', 'https://media.licdn.com/dms/image/v2/D560BAQGl6wXW4W8LJg/company-logo_100_100/B56aD1hym8IEAI-/0/1790825671349/techholding_logo?e=2147483647&v=beta&t=6AT4cXDihm7X4FJepuTEGlNsXZ_Lu_3whI4Tkc-ZjT4', 'Ahmedabad, Gujarat, India', '2026-10-22', '2 months ago', 'https://in.linkedin.com/jobs/view/lead-software-engineer-c%23-net-at-tech-holding-4482458104?position=8&pageNum=10&refId=9iXvRZBvTeYORBCAMACn0g%3D%3D&trackingId=IvuZ2hQOpMdWIwxQ%2Beei%2FA%3D%3D', '2026-12-27 05:24:04', '2026-12-27 05:24:04'),
(1, '4482895548', 4, 'Senior Software Engineer -  C# / .NET', 'full stack', 'Tech Holding', 'https://www.linkedin.com/company/techholding?trk=public_jobs_jserp-result_job-search-card-subtitle', 'https://media.licdn.com/dms/image/v2/D560BAQGl6wXW4W8LJg/company-logo_100_100/B56aD1hym8IEAI-/0/1790825671349/techholding_logo?e=2147483647&v=beta&t=6AT4cXDihm7X4FJepuTEGlNsXZ_Lu_3whI4Tkc-ZjT4', 'Ahmedabad, Gujarat, India', '2026-11-19', '1 month ago', 'https://in.linkedin.com/jobs/view/senior-software-engineer-c%23-net-at-tech-holding-4482895548?position=60&pageNum=0&refId=RBQJcBduy0VssfmndXpl8g%3D%3D&trackingId=%2FrcbP2fhJmpQh9M0CE5Gcw%3D%3D', '2026-12-27 05:13:07', '2026-12-27 09:37:54'),
(1, '4482968229', 2, 'Salesforce Developer', 'sde', 'IDRMS Technologies Pvt Ltd', 'https://in.linkedin.com/company/idrms-technologies-pvt-ltd?trk=public_jobs_jserp-result_job-search-card-subtitle', 'https://media.licdn.com/dms/image/v2/D560BAQFwYJ7DqFEHag/company-logo_100_100/company-logo_100_100/0/1704090180056?e=2147483647&v=beta&t=iByXP4F8pPaJsoVndlVnp8fNR7DNKeoc50YiXj4tvhM', 'Ahmedabad, Gujarat, India', '2026-10-26', '2 months ago', 'https://in.linkedin.com/jobs/view/salesforce-developer-at-idrms-technologies-pvt-ltd-4482968229?position=5&pageNum=10&refId=9iXvRZBvTeYORBCAMACn0g%3D%3D&trackingId=zuUxtaXKIpLY2jPkAro9Dg%3D%3D', '2026-12-27 05:24:04', '2026-12-27 05:24:04'),
(1, '4483632901', 2, 'Golang Developer', 'sde', 'Armakuni', 'https://uk.linkedin.com/company/armakuni?trk=public_jobs_jserp-result_job-search-card-subtitle', 'https://media.licdn.com/dms/image/v2/D4D0BAQHAVkBy1FM9Mg/company-logo_100_100/B4DZuNgQ_DHwAQ-/0/1767605604842/armakuni_logo?e=2147483647&v=beta&t=y1n3WLFndbC1QSmiAUqCQd4prB8EhQJ7udj70KqPazY', 'Ahmedabad, Gujarat, India', '2026-10-27', '2 months ago', 'https://in.linkedin.com/jobs/view/golang-developer-at-armakuni-4483632901?position=35&pageNum=0&refId=8mdM2QZGmlZ3sUHnOk9N5w%3D%3D&trackingId=1ged9i9wCD2xAlcIpprW7g%3D%3D', '2026-12-27 05:13:07', '2026-12-27 09:36:27'),
(1, '4487459263', 4, 'Principal Full Stack Engineer', 'full stack', 'Shipmnts.com', 'https://in.linkedin.com/company/shipmnts?trk=public_jobs_jserp-result_job-search-card-subtitle', 'https://media.licdn.com/dms/image/v2/D4D0BAQGX-2YkP_Ui_g/company-logo_100_100/B4DZnxhJEDKQAQ-/0/1760693621535/shipmnts_logo?e=2147483647&v=beta&t=6-ZzLhq8M0v9wduAYO5GckD3UuqlgzhekgB4lyYIblg', 'Ahmedabad, Gujarat, India', '2026-11-10', '1 month ago', 'https://in.linkedin.com/jobs/view/principal-full-stack-engineer-at-shipmnts-com-4487459263?position=8&pageNum=0&refId=RBQJcBduy0VssfmndXpl8g%3D%3D&trackingId=kPvhcseCKk8NDdiPPSAabg%3D%3D', '2026-12-27 05:13:07', '2026-12-27 09:37:54'),
(1, '4488305379', 4, 'WordPress Developer', 'full stack', 'NetFillip Technologies Private Limited', 'https://in.linkedin.com/company/netfillip-technologies-private-limited?trk=public_jobs_jserp-result_job-search-card-subtitle', 'https://media.licdn.com/dms/image/v2/C4D0BAQEitRlYd93B1w/company-logo_100_100/company-logo_100_100/0/1631348355682?e=2147483647&v=beta&t=ku9y84JXZuhdDNE3mA7dXhCy1m0f6PRtcsQRA7kA1JM', 'Ahmedabad, Gujarat, India', '2026-11-10', '1 month ago', 'https://in.linkedin.com/jobs/view/wordpress-developer-at-netfillip-technologies-private-limited-4488305379?position=48&pageNum=0&refId=RBQJcBduy0VssfmndXpl8g%3D%3D&trackingId=8uKrT%2FzHmPStLYmrSioVZA%3D%3D', '2026-12-27 05:49:48', '2026-12-27 09:37:54'),
(1, '4489340992', 2, 'Shopify & WordPress Developer Intern', 'sde intern', 'Inspia Technologies', 'https://in.linkedin.com/company/inspia-technologies?trk=public_jobs_jserp-result_job-search-card-subtitle', 'https://media.licdn.com/dms/image/v2/D4D0BAQG5IQWNIA1nlA/img-crop_100/B4DZegzRI7HAAQ-/0/1750749484679?e=2147483647&v=beta&t=A-SNASBImThp_sSLzT3iShshhYuoDLPH-nsxBgGzE2k', 'Ahmedabad, Gujarat, India', '2026-11-14', '1 month ago', 'https://in.linkedin.com/jobs/view/shopify-wordpress-developer-intern-at-inspia-technologies-4489340992?position=6&pageNum=0&refId=fqhw%2FCgMS0%2BxH%2F2CuZrjDQ%3D%3D&trackingId=k7jTPyGTYkNE9fX1Jo%2FX4w%3D%3D', '2026-12-27 04:34:59', '2026-12-27 04:57:26'),
(1, '4489757515', 4, 'Assistant Manager', 'full stack', 'Adani Enterprises Limited', 'https://in.linkedin.com/company/adani-enterprises-ltd-?trk=public_jobs_jserp-result_job-search-card-subtitle', 'https://media.licdn.com/dms/image/v2/C4D0BAQHWfWqyjHfUdw/company-logo_100_100-alternative/company-logo_100_100-alternative/0/1630574206808/adani_enterprises_ltd__logo?e=2147483647&v=beta&t=3ZJGwb70Nhz2PFEaBsMSLmy64EDcnEipxrPa98fOFkM', 'Ahmedabad, Gujarat, India', '2026-12-07', '2 weeks ago', 'https://in.linkedin.com/jobs/view/assistant-manager-at-adani-enterprises-limited-4489757515?position=27&pageNum=0&refId=RBQJcBduy0VssfmndXpl8g%3D%3D&trackingId=V51LtpikmcKd0r%2BmIO9xiQ%3D%3D', '2026-12-27 05:13:07', '2026-12-27 09:37:54'),
(1, '4490637650', 4, 'Assistant Manager', 'full stack', 'Adani Group', 'https://in.linkedin.com/company/adani-group?trk=public_jobs_jserp-result_job-search-card-subtitle', 'https://media.licdn.com/dms/image/v2/C560BAQHkw3-_Vbmv_w/company-logo_100_100/company-logo_100_100/0/1630592177979/adani_group_logo?e=2147483647&v=beta&t=2gDH1X9lhH96t_hIyGVmldJi0yqjgiRUuGRhRex2T38', 'Ahmedabad, Gujarat, India', '2026-12-07', '2 weeks ago', 'https://in.linkedin.com/jobs/view/assistant-manager-at-adani-group-4490637650?position=23&pageNum=0&refId=RBQJcBduy0VssfmndXpl8g%3D%3D&trackingId=lj8g%2FtuxEawQtjxWR6XrEw%3D%3D', '2026-12-27 05:13:07', '2026-12-27 09:37:54'),
(1, '4491745275', 4, 'Laravel Developer', 'full stack', 'Aims Infosoft', 'https://in.linkedin.com/company/aims-infosoft?trk=public_jobs_jserp-result_job-search-card-subtitle', 'https://media.licdn.com/dms/image/v2/C4D0BAQEILQKSd5qJpg/company-logo_100_100/company-logo_100_100/0/1651034520238/aims_infosoft_logo?e=2147483647&v=beta&t=P2GEmK-VI5CFOMlY5Z7sWuTvr-62UlaDsTVgZ0Xt0AU', 'Ahmedabad, Gujarat, India', '2026-11-17', '1 month ago', 'https://in.linkedin.com/jobs/view/laravel-developer-at-aims-infosoft-4491745275?position=57&pageNum=0&refId=RBQJcBduy0VssfmndXpl8g%3D%3D&trackingId=awUmYyZZNa57DZnwvyujvA%3D%3D', '2026-12-27 05:24:04', '2026-12-27 09:37:54'),
(1, '4492295117', 4, 'Dotnet Developer', 'full stack', 'Prudent Corporate Advisory Services Ltd.', 'https://in.linkedin.com/company/prudent-corporate-advisory-services?trk=public_jobs_jserp-result_job-search-card-subtitle', 'https://media.licdn.com/dms/image/v2/D4D0BAQH2Lp5nEFpPTQ/company-logo_100_100/B4DZbNDjJPHsAQ-/0/1747196982631/prudent_corporate_advisory_services_logo?e=2147483647&v=beta&t=KzpQD93FIo25vR-FD-ArmT5ExbIufy67MJC2XvlNBw4', 'Ahmedabad, Gujarat, India', '2026-12-18', '1 week ago', 'https://in.linkedin.com/jobs/view/dotnet-developer-at-prudent-corporate-advisory-services-ltd-4492295117?position=7&pageNum=0&refId=RBQJcBduy0VssfmndXpl8g%3D%3D&trackingId=Hk0br7ntnm6zAOwP2EmLmA%3D%3D', '2026-12-27 05:13:07', '2026-12-27 09:37:54'),
(1, '4492815098', 4, 'Senior Software Engineer (AI & Cloud)', 'full stack', 'Techify Solutions Pvt Ltd', 'https://in.linkedin.com/company/techify-solutions-pvt-ltd?trk=public_jobs_jserp-result_job-search-card-subtitle', 'https://media.licdn.com/dms/image/v2/C4E0BAQFMfuKEtkDeGA/company-logo_100_100/company-logo_100_100/0/1633590742751/techify_solutions_pvt_ltd_logo?e=2147483647&v=beta&t=fZbB5gfv0HVkc1-jaQlY8ZFpZO-MeBypmnDNmK712Ps', 'Ahmedabad, Gujarat, India', '2026-11-20', '1 month ago', 'https://in.linkedin.com/jobs/view/senior-software-engineer-ai-cloud-at-techify-solutions-pvt-ltd-4492815098?position=41&pageNum=0&refId=RBQJcBduy0VssfmndXpl8g%3D%3D&trackingId=R4zigke8kSKM9t7SIUB9CQ%3D%3D', '2026-12-27 05:49:48', '2026-12-27 09:37:54'),
(1, '4493431297', 4, 'ASP.NET MVC/Core Developer', 'full stack', 'PRISHUSOFT', 'https://in.linkedin.com/company/prishusoft?trk=public_jobs_jserp-result_job-search-card-subtitle', 'https://media.licdn.com/dms/image/v2/C510BAQFUeA45rIo-tA/company-logo_100_100/company-logo_100_100/0/1631366342746?e=2147483647&v=beta&t=jSwD2tGXBdBZCRDTe0L9iqLvfb6QVYJiWeNP5vn3h3s', 'Ahmedabad, Gujarat, India', '2026-11-25', '1 month ago', 'https://in.linkedin.com/jobs/view/asp-net-mvc-core-developer-at-prishusoft-4493431297?position=43&pageNum=0&refId=RBQJcBduy0VssfmndXpl8g%3D%3D&trackingId=LfnAS57lDhMh%2B2NxaJHYUA%3D%3D', '2026-12-27 05:13:07', '2026-12-27 09:37:54'),
(1, '4494513918', 4, 'Principal Software Engineer / Solution Architect', 'full stack', 'ProductSquads', 'https://in.linkedin.com/company/productsquadss?trk=public_jobs_jserp-result_job-search-card-subtitle', 'https://media.licdn.com/dms/image/v2/D560BAQHs-iluWeTOaA/company-logo_100_100/company-logo_100_100/0/1718359809077/productsquadss_logo?e=2147483647&v=beta&t=IGVt7Z94TESqFNLgmOlb-bhJtmAYfoIjpHdG-THlSCU', 'Ahmedabad, Gujarat, India', '2026-11-30', '3 weeks ago', 'https://in.linkedin.com/jobs/view/principal-software-engineer-solution-architect-at-productsquads-4494513918?position=44&pageNum=0&refId=RBQJcBduy0VssfmndXpl8g%3D%3D&trackingId=6u9kXc7x3FF7ZMdRNgS2Aw%3D%3D', '2026-12-27 05:49:48', '2026-12-27 09:37:54');
INSERT INTO `agent_user_jobs` (`user_id`, `job_id`, `rule_id`, `job_title`, `search_keyword`, `company_name`, `company_url`, `company_logo`, `location`, `posted_date`, `posted_text`, `job_url`, `found_at`, `updated_at`) VALUES
(1, '4495938145', 2, 'PHP Laravel Developer', 'sde', 'Parex Technologies Pvt. Ltd.', 'https://in.linkedin.com/company/parex-technologies?trk=public_jobs_jserp-result_job-search-card-subtitle', 'https://media.licdn.com/dms/image/v2/D4D0BAQFbn3czv9wnVw/company-logo_100_100/B4DaE.dLeTLEAM-/0/1792049199210/parex_technologies_logo?e=2147483647&v=beta&t=4R1RTM4lRySiJbY92DF8egs34F5QJI5WGk9qMIN5VUI', 'Ahmedabad, Gujarat, India', '2026-11-30', '3 weeks ago', 'https://in.linkedin.com/jobs/view/php-laravel-developer-at-parex-technologies-pvt-ltd-4495938145?position=47&pageNum=0&refId=8mdM2QZGmlZ3sUHnOk9N5w%3D%3D&trackingId=jwxPHqpL726OENv6scgJFA%3D%3D', '2026-12-27 05:13:07', '2026-12-27 09:36:27'),
(1, '4496012878', 2, 'PHP Developer', 'sde', 'CMExpertise Infotech Pvt. Ltd.', 'https://in.linkedin.com/company/cmexpertise-infotech?trk=public_jobs_jserp-result_job-search-card-subtitle', 'https://media.licdn.com/dms/image/v2/C4D0BAQH2EQOTWjmSQg/company-logo_100_100/company-logo_100_100/0/1663665421631/cmexpertise_infotech_logo?e=2147483647&v=beta&t=SR2-Goan1aBUe5GjgbZAXujh1WYldxLlup_hMPB7WgU', 'Ahmedabad, Gujarat, India', '2026-11-28', '4 weeks ago', 'https://in.linkedin.com/jobs/view/php-developer-at-cmexpertise-infotech-pvt-ltd-4496012878?position=8&pageNum=7&refId=O6Gp%2BwtN%2Bpiw33UhfaqreA%3D%3D&trackingId=iTHrPEy5zTvbuf8YlDm1kg%3D%3D', '2026-12-27 05:24:04', '2026-12-27 05:24:04'),
(1, '4496708965', 2, 'Software Engineer', 'sde', 'Cisco', 'https://www.linkedin.com/company/cisco?trk=public_jobs_jserp-result_job-search-card-subtitle', 'https://media.licdn.com/dms/image/v2/D560BAQFYnR_Zrm87Dg/company-logo_100_100/B56ZnMyVr4HUAQ-/0/1760077372453/cisco_logo?e=2147483647&v=beta&t=-FnJBwOSzJBs2mZI3Vt8hsrLNZhBuwEXpMas5hClACE', 'Ahmedabad, Gujarat, India', '2026-12-22', '4 days ago', 'https://in.linkedin.com/jobs/view/software-engineer-at-cisco-4496708965?position=48&pageNum=0&refId=8mdM2QZGmlZ3sUHnOk9N5w%3D%3D&trackingId=3pzKkQ9NMzEl7Ts3b7ex5w%3D%3D', '2026-12-27 05:13:07', '2026-12-27 09:36:27'),
(1, '4496773403', 4, 'Senior Software Engineer (.Net Full Stack Developer)', 'full stack', 'PairSoft', 'https://www.linkedin.com/company/pairsoft?trk=public_jobs_jserp-result_job-search-card-subtitle', 'https://media.licdn.com/dms/image/v2/C4D0BAQE7J9DEwEyLiw/company-logo_100_100/company-logo_100_100/0/1632067221015/pairsoft_logo?e=2147483647&v=beta&t=WTEiZwDehYyiRQtlNkkUcRexqck5jGKyAgS6CUtOZls', 'Ahmedabad, Gujarat, India', '2026-12-01', '3 weeks ago', 'https://in.linkedin.com/jobs/view/senior-software-engineer-net-full-stack-developer-at-pairsoft-4496773403?position=4&pageNum=0&refId=RBQJcBduy0VssfmndXpl8g%3D%3D&trackingId=iuT5fWgPZMT4XzEatYjJeA%3D%3D', '2026-12-27 05:13:07', '2026-12-27 09:37:54'),
(1, '4496834985', 4, 'Senior Full-Stack Engineer – (React / TypeScript / Python / Snowflake)', 'full stack', 'Neurensic', 'https://www.linkedin.com/company/neurensic-inc-?trk=public_jobs_jserp-result_job-search-card-subtitle', 'https://media.licdn.com/dms/image/v2/C4D0BAQEvm3sewdWJrA/company-logo_100_100/company-logo_100_100/0/1631324585184?e=2147483647&v=beta&t=FeWAfOZbj31CEGjqO8zcR-Z8QDuZ_3snu-t5WqSD23I', 'Greater Ahmedabad Area', '2026-12-08', '2 weeks ago', 'https://in.linkedin.com/jobs/view/senior-full-stack-engineer-%E2%80%93-react-typescript-python-snowflake-at-neurensic-4496834985?position=24&pageNum=0&refId=RBQJcBduy0VssfmndXpl8g%3D%3D&trackingId=oci2WnCXfg2gsPjr3OWMtw%3D%3D', '2026-12-27 05:13:07', '2026-12-27 09:37:54'),
(1, '4496844408', 4, 'Snowflake Engineer', 'full stack', 'Neurensic', 'https://www.linkedin.com/company/neurensic-inc-?trk=public_jobs_jserp-result_job-search-card-subtitle', 'https://media.licdn.com/dms/image/v2/C4D0BAQEvm3sewdWJrA/company-logo_100_100/company-logo_100_100/0/1631324585184?e=2147483647&v=beta&t=FeWAfOZbj31CEGjqO8zcR-Z8QDuZ_3snu-t5WqSD23I', 'Greater Ahmedabad Area', '2026-12-08', '2 weeks ago', 'https://in.linkedin.com/jobs/view/snowflake-engineer-at-neurensic-4496844408?position=59&pageNum=0&refId=RBQJcBduy0VssfmndXpl8g%3D%3D&trackingId=ZXievbGHFvj9xNEHmD%2Fg%2Fw%3D%3D', '2026-12-27 05:49:48', '2026-12-27 09:37:54'),
(1, '4496854933', 4, 'Full Stack Engineer', 'full stack', 'Adept Global', 'https://in.linkedin.com/company/adeptglobal?trk=public_jobs_jserp-result_job-search-card-subtitle', 'https://media.licdn.com/dms/image/v2/D4D0BAQE4idapSV0Wvg/company-logo_100_100/B4DZ.oA0hMIEAI-/0/1785230215901/adeptglobal_logo?e=2147483647&v=beta&t=NIl2O44BCOd18sv-P4mypgbfJDNpM4nPS_Z-xBTH0bA', 'Ahmedabad, Gujarat, India', '2026-12-08', '2 weeks ago', 'https://in.linkedin.com/jobs/view/full-stack-engineer-at-adept-global-4496854933?position=10&pageNum=0&refId=RBQJcBduy0VssfmndXpl8g%3D%3D&trackingId=zPaV1PBIs%2BE2P9bVBNBM4A%3D%3D', '2026-12-27 05:13:07', '2026-12-27 09:37:54'),
(1, '4496922944', 4, 'Senior Full-Stack Engineer – (React / TypeScript / Python / Snowflake)', 'full stack', 'Trading Technologies', 'https://www.linkedin.com/company/trading-technologies?trk=public_jobs_jserp-result_job-search-card-subtitle', 'https://media.licdn.com/dms/image/v2/C560BAQE2T-Km6kL9DA/company-logo_100_100/company-logo_100_100/0/1631349353774?e=2147483647&v=beta&t=UDIR68tc1O_3iYe9y23PPYVJlqrf5GZwsLX-DBhOYXk', 'Greater Ahmedabad Area', '2026-12-24', '2 days ago', 'https://in.linkedin.com/jobs/view/senior-full-stack-engineer-%E2%80%93-react-typescript-python-snowflake-at-trading-technologies-4496922944?position=22&pageNum=0&refId=RBQJcBduy0VssfmndXpl8g%3D%3D&trackingId=wMn8eL0FkZ002WZaQY7llw%3D%3D', '2026-12-27 05:13:07', '2026-12-27 09:37:54'),
(1, '4497427245', 4, 'Principal Architect', 'full stack', 'ProductSquads', 'https://in.linkedin.com/company/productsquadss?trk=public_jobs_jserp-result_job-search-card-subtitle', 'https://media.licdn.com/dms/image/v2/D560BAQHs-iluWeTOaA/company-logo_100_100/company-logo_100_100/0/1718359809077/productsquadss_logo?e=2147483647&v=beta&t=IGVt7Z94TESqFNLgmOlb-bhJtmAYfoIjpHdG-THlSCU', 'Ahmedabad, Gujarat, India', '2026-12-08', '2 weeks ago', 'https://in.linkedin.com/jobs/view/principal-architect-at-productsquads-4497427245?position=51&pageNum=0&refId=RBQJcBduy0VssfmndXpl8g%3D%3D&trackingId=mYqYfhdYGmcKo75kz2%2BIwA%3D%3D', '2026-12-27 05:49:48', '2026-12-27 09:37:54'),
(1, '4497439088', 4, 'Senior Application Software Engineer', 'full stack', 'Oracle', 'https://www.linkedin.com/company/oracle?trk=public_jobs_jserp-result_job-search-card-subtitle', 'https://media.licdn.com/dms/image/v2/D4E0BAQHYCgYovUuPtQ/company-logo_100_100/company-logo_100_100/0/1665755678957/oracle_logo?e=2147483647&v=beta&t=55lZDJhHdt3oPj2_gdPpymKz6Wv_9atXeO-CBFzAm6c', 'Ahmedabad, Gujarat, India', '2026-12-08', '2 weeks ago', 'https://in.linkedin.com/jobs/view/senior-application-software-engineer-at-oracle-4497439088?position=55&pageNum=0&refId=RBQJcBduy0VssfmndXpl8g%3D%3D&trackingId=6z8c47Z26P1MXAZTcK3jaw%3D%3D', '2026-12-27 05:49:48', '2026-12-27 09:37:54'),
(1, '4497515240', 4, 'Snowflake Engineer', 'full stack', 'Trading Technologies', 'https://www.linkedin.com/company/trading-technologies?trk=public_jobs_jserp-result_job-search-card-subtitle', 'https://media.licdn.com/dms/image/v2/C560BAQE2T-Km6kL9DA/company-logo_100_100/company-logo_100_100/0/1631349353774?e=2147483647&v=beta&t=UDIR68tc1O_3iYe9y23PPYVJlqrf5GZwsLX-DBhOYXk', 'Greater Ahmedabad Area', '2026-12-25', '1 day ago', 'https://in.linkedin.com/jobs/view/snowflake-engineer-at-trading-technologies-4497515240?position=52&pageNum=0&refId=RBQJcBduy0VssfmndXpl8g%3D%3D&trackingId=uEfpKptykJfBP4EaE7TCqw%3D%3D', '2026-12-27 05:49:48', '2026-12-27 09:37:54'),
(1, '4497602693', 4, 'Technical Lead- ROR/Python', 'full stack', 'Azilen Technologies', 'https://www.linkedin.com/company/azilentechnologies?trk=public_jobs_jserp-result_job-search-card-subtitle', 'https://media.licdn.com/dms/image/v2/D4D0BAQHEoQHm_fGmJQ/company-logo_100_100/company-logo_100_100/0/1736431271649/azilentechnologies_logo?e=2147483647&v=beta&t=GchmgZzWpbJ8Gl4rW4cAJb3in3RmO__nJLgShyUs_Z8', 'Ahmedabad, Gujarat, India', '2026-12-02', '3 weeks ago', 'https://in.linkedin.com/jobs/view/technical-lead-ror-python-at-azilen-technologies-4497602693?position=29&pageNum=0&refId=RBQJcBduy0VssfmndXpl8g%3D%3D&trackingId=S6Bsm%2BAmqBR1LMf2v6S3qA%3D%3D', '2026-12-27 05:49:48', '2026-12-27 09:37:54'),
(1, '4497607584', 4, 'Senior Software Engineer- .Net+Angular', 'full stack', 'Azilen Technologies', 'https://www.linkedin.com/company/azilentechnologies?trk=public_jobs_jserp-result_job-search-card-subtitle', 'https://media.licdn.com/dms/image/v2/D4D0BAQHEoQHm_fGmJQ/company-logo_100_100/company-logo_100_100/0/1736431271649/azilentechnologies_logo?e=2147483647&v=beta&t=GchmgZzWpbJ8Gl4rW4cAJb3in3RmO__nJLgShyUs_Z8', 'Ahmedabad, Gujarat, India', '2026-12-02', '3 weeks ago', 'https://in.linkedin.com/jobs/view/senior-software-engineer-net%2Bangular-at-azilen-technologies-4497607584?position=11&pageNum=0&refId=RBQJcBduy0VssfmndXpl8g%3D%3D&trackingId=5P6dzLmLm8e%2FBZleUiIGOA%3D%3D', '2026-12-27 05:13:07', '2026-12-27 09:37:54'),
(1, '4497861792', 3, 'Digital Marketing Internship in Ahmedabad', 'ai intern', 'Sedani Digital ( Ptenote.com  PlaceMeRight.com )', 'https://in.linkedin.com/company/sedani-digital-private-limited?trk=public_jobs_jserp-result_job-search-card-subtitle', 'https://media.licdn.com/dms/image/v2/D4D0BAQEjpEHQcXx9RQ/company-logo_100_100/B4DZ26eupUIEAQ-/0/1776950111334/sedani_digital_private_limited_logo?e=2147483647&v=beta&t=jrPD9mBKCmyPAJ6GWKdMqs_-SBFyS-9VCMFbJa1sQ6c', 'Ahmedabad, Gujarat, India', '2026-12-03', '3 weeks ago', 'https://in.linkedin.com/jobs/view/digital-marketing-internship-in-ahmedabad-at-sedani-digital-ptenote-com-placemeright-com-4497861792?position=8&pageNum=0&refId=fCM03MOTFps6MsaiQIT8sA%3D%3D&trackingId=IpuacoAbF%2FDl0y07sI9Vtw%3D%3D', '2026-12-27 05:09:25', '2026-12-27 09:37:07'),
(1, '4498306203', 4, 'MERN Stack Developer Lead', 'full stack', 'Solvios', 'https://www.linkedin.com/company/solvios?trk=public_jobs_jserp-result_job-search-card-subtitle', 'https://media.licdn.com/dms/image/v2/D4D0BAQEk6ekDGzi04g/company-logo_100_100/B4DZ.TkaNWIIAQ-/0/1784887223545/solviostech_logo?e=2147483647&v=beta&t=nmjrtiwrmdaFQdK-nutemm12PkqAhftUtzeucE4-oYk', 'Ahmedabad, Gujarat, India', '2026-12-09', '2 weeks ago', 'https://in.linkedin.com/jobs/view/mern-stack-developer-lead-at-solvios-4498306203?position=34&pageNum=0&refId=RBQJcBduy0VssfmndXpl8g%3D%3D&trackingId=E0hy%2Fa062GYEg3AJ2Qobfg%3D%3D', '2026-12-27 05:49:48', '2026-12-27 09:37:54'),
(1, '4498644362', 4, 'Senior Full-Stack Engineer – (React / TypeScript / Python / Snowflake)', 'full stack', 'RCM-X', 'https://www.linkedin.com/company/rcm-x?trk=public_jobs_jserp-result_job-search-card-subtitle', 'https://media.licdn.com/dms/image/v2/C510BAQET4f5P6N1Xcg/company-logo_100_100/company-logo_100_100/0/1631320876535?e=2147483647&v=beta&t=a3mwAN9YPifN-j2colen1kbZDxSZp44J4KfJla6QsJ4', 'Greater Ahmedabad Area', '2026-12-07', '2 weeks ago', 'https://in.linkedin.com/jobs/view/senior-full-stack-engineer-%E2%80%93-react-typescript-python-snowflake-at-rcm-x-4498644362?position=18&pageNum=0&refId=RBQJcBduy0VssfmndXpl8g%3D%3D&trackingId=iwWCETKhQHkzdk%2F6aZREIg%3D%3D', '2026-12-27 05:13:07', '2026-12-27 09:37:54'),
(1, '4498685764', 4, 'Senior Full-Stack Developer – Architecture & AI', 'full stack', 'Linearloop', 'https://in.linkedin.com/company/linearloop?trk=public_jobs_jserp-result_job-search-card-subtitle', 'https://media.licdn.com/dms/image/v2/D4D0BAQFMsp7aFblaLA/company-logo_100_100/B4DZ6M16IvJUAI-/0/1780479402818/linearloop_logo?e=2147483647&v=beta&t=zsIpawlt5GdIhtC8mtyxE_YDg9Av5uFC4mYsw0kkPHs', 'Ahmedabad, Gujarat, India', '2026-12-08', '2 weeks ago', 'https://in.linkedin.com/jobs/view/senior-full-stack-developer-%E2%80%93-architecture-ai-at-linearloop-4498685764?position=12&pageNum=0&refId=RBQJcBduy0VssfmndXpl8g%3D%3D&trackingId=kfsThmY4F%2Fn6T4HF7EBz0g%3D%3D', '2026-12-27 05:49:48', '2026-12-27 09:37:54'),
(1, '4499090952', 4, 'Frontend Developer', 'full stack', 'Australian Premium Solar (India) Ltd.', 'https://in.linkedin.com/company/australian-premium-solar-india-ltd?trk=public_jobs_jserp-result_job-search-card-subtitle', 'https://media.licdn.com/dms/image/v2/D4D0BAQEbh7e7V53hQg/company-logo_100_100/B4DZeQ2MsTH4AQ-/0/1750481817203/australian_premium_solar_india_ltd_logo?e=2147483647&v=beta&t=6DxF54QpqxbUjKLq4-CNZylZ2GkMEOOUp1YiAgp9PP4', 'Ahmedabad, Gujarat, India', '2026-12-09', '2 weeks ago', 'https://in.linkedin.com/jobs/view/frontend-developer-at-australian-premium-solar-india-ltd-4499090952?position=16&pageNum=0&refId=RBQJcBduy0VssfmndXpl8g%3D%3D&trackingId=Mac1YefHU9bt%2BGgEvR3sWw%3D%3D', '2026-12-27 05:49:48', '2026-12-27 09:37:54'),
(1, '4499192031', 2, 'Senior Platform Software Engineer', 'sde', 'Oracle', 'https://www.linkedin.com/company/oracle?trk=public_jobs_jserp-result_job-search-card-subtitle', 'https://media.licdn.com/dms/image/v2/D4E0BAQHYCgYovUuPtQ/company-logo_100_100/company-logo_100_100/0/1665755678957/oracle_logo?e=2147483647&v=beta&t=55lZDJhHdt3oPj2_gdPpymKz6Wv_9atXeO-CBFzAm6c', 'Ahmedabad, Gujarat, India', '2026-12-11', '2 weeks ago', 'https://in.linkedin.com/jobs/view/senior-platform-software-engineer-at-oracle-4499192031?position=3&pageNum=0&refId=8mdM2QZGmlZ3sUHnOk9N5w%3D%3D&trackingId=9r43v58LtA%2FVibqBjDKhEQ%3D%3D', '2026-12-27 05:13:07', '2026-12-27 09:36:27'),
(1, '4499486669', 4, 'Senior Full-Stack Engineer – (React / TypeScript / Python / Snowflake)', 'full stack', 'Pacific Asia Tech Trade Inc', 'https://www.linkedin.com/company/pacific-asia-tech-trade-inc?trk=public_jobs_jserp-result_job-search-card-subtitle', 'https://static.licdn.com/aero-v1/sc/h/6puxblwmhnodu6fjircz4dn4h', 'Greater Ahmedabad Area', '2026-12-08', '2 weeks ago', 'https://in.linkedin.com/jobs/view/senior-full-stack-engineer-%E2%80%93-react-typescript-python-snowflake-at-pacific-asia-tech-trade-inc-4499486669?position=33&pageNum=0&refId=RBQJcBduy0VssfmndXpl8g%3D%3D&trackingId=nBlH7nzbdZ%2BlmNOSP6oqkA%3D%3D', '2026-12-27 05:13:07', '2026-12-27 09:37:54'),
(1, '4499556428', 2, 'Senior .NET Core Developer', 'sde', 'Tata Electronics', 'https://in.linkedin.com/company/tataelectronicspvtltd?trk=public_jobs_jserp-result_job-search-card-subtitle', 'https://media.licdn.com/dms/image/v2/D560BAQGUfMOwSwX5Nw/company-logo_100_100/company-logo_100_100/0/1733900139257/tataelectronicspvtltd_logo?e=2147483647&v=beta&t=LchxnMHArGoJ86HLP3k9wArV2LGzf-uNrluEF28USKI', 'Ahmedabad, Gujarat, India', '2026-12-12', '2 weeks ago', 'https://in.linkedin.com/jobs/view/senior-net-core-developer-at-tata-electronics-4499556428?position=2&pageNum=0&refId=8mdM2QZGmlZ3sUHnOk9N5w%3D%3D&trackingId=MMguvOaW7X%2FEDbHkOJs2%2Bw%3D%3D', '2026-12-27 05:13:07', '2026-12-27 09:36:27'),
(1, '4500669914', 2, 'Junior Boomi Developer', 'sde', 'Solvative', 'https://www.linkedin.com/company/solvative?trk=public_jobs_jserp-result_job-search-card-subtitle', 'https://media.licdn.com/dms/image/v2/D4D0BAQHQ5H54psYh_g/company-logo_100_100/B4DaKYgLumGYAM-/0/1797854903737/solvative_logo?e=2147483647&v=beta&t=U8Jt9hvHzxV6kPFVsCCjxsYrnZ86k9a_7fXqsm1vrqo', 'Ahmedabad, Gujarat, India', '2026-12-10', '2 weeks ago', 'https://in.linkedin.com/jobs/view/junior-boomi-developer-at-solvative-4500669914?position=9&pageNum=10&refId=9iXvRZBvTeYORBCAMACn0g%3D%3D&trackingId=22px8vUXXlqDk7QiSYVxCQ%3D%3D', '2026-12-27 05:24:04', '2026-12-27 05:24:04'),
(1, '4500855815', 2, 'AI ML Python Developer', 'sde', 'Arrow Electronics', 'https://www.linkedin.com/company/arrow-electronics?trk=public_jobs_jserp-result_job-search-card-subtitle', 'https://media.licdn.com/dms/image/v2/C4E0BAQE9izZrjummQQ/company-logo_100_100/company-logo_100_100/0/1679065099095/arrow_electronics_logo?e=2147483647&v=beta&t=aCLdUZmZHqYTGNJIcseqzJqQ1RstDpse2F7T-11v5zU', 'Ahmedabad, Gujarat, India', '2026-12-10', '2 weeks ago', 'https://in.linkedin.com/jobs/view/ai-ml-python-developer-at-arrow-electronics-4500855815?position=52&pageNum=0&refId=8mdM2QZGmlZ3sUHnOk9N5w%3D%3D&trackingId=w770%2FBHA5gxPO25KiYuUZw%3D%3D', '2026-12-27 05:13:07', '2026-12-27 09:36:27'),
(1, '4501162615', 2, 'Senior Platform Software Engineer (C/C++ Language)', 'sde', 'Oracle', 'https://www.linkedin.com/company/oracle?trk=public_jobs_jserp-result_job-search-card-subtitle', 'https://media.licdn.com/dms/image/v2/D4E0BAQHYCgYovUuPtQ/company-logo_100_100/company-logo_100_100/0/1665755678957/oracle_logo?e=2147483647&v=beta&t=55lZDJhHdt3oPj2_gdPpymKz6Wv_9atXeO-CBFzAm6c', 'Ahmedabad, Gujarat, India', '2026-12-17', '1 week ago', 'https://in.linkedin.com/jobs/view/senior-platform-software-engineer-c-c%2B%2B-language-at-oracle-4501162615?position=6&pageNum=0&refId=8mdM2QZGmlZ3sUHnOk9N5w%3D%3D&trackingId=muKcsvWNrcFT1BXVOyOWBg%3D%3D', '2026-12-27 05:13:07', '2026-12-27 09:36:27'),
(1, '4501219570', 3, 'Sales & Marketing Associate (Interns)', 'ai intern', 'iCreative Technologies', 'https://www.linkedin.com/company/icreative-technologies?trk=public_jobs_jserp-result_job-search-card-subtitle', 'https://media.licdn.com/dms/image/v2/C4E0BAQE8YU4HNLpnEg/company-logo_100_100/company-logo_100_100/0/1631343932978?e=2147483647&v=beta&t=WkKzH9gYBYLanxivQzQj1n9KAIbEs7tDOvZnmEKwLe4', 'Ahmedabad, Gujarat, India', '2026-12-14', '1 week ago', 'https://in.linkedin.com/jobs/view/sales-marketing-associate-interns-at-icreative-technologies-4501219570?position=5&pageNum=0&refId=fCM03MOTFps6MsaiQIT8sA%3D%3D&trackingId=07MDb6KnsEliFwLhctnCbQ%3D%3D', '2026-12-27 05:09:25', '2026-12-27 09:37:07'),
(1, '4501433527', 2, 'Senior Python Developer', 'sde', 'unreconciled', 'https://uk.linkedin.com/company/unreconciled?trk=public_jobs_jserp-result_job-search-card-subtitle', 'https://media.licdn.com/dms/image/v2/D560BAQFArHdTYhuaDw/company-logo_100_100/company-logo_100_100/0/1733144199396/unreconciled_logo?e=2147483647&v=beta&t=QRWWGIbfWr9snkI9IbpoYYyb2WoKYpSdedVGJ0qTCtg', 'Ahmedabad, Gujarat, India', '2026-12-15', '1 week ago', 'https://in.linkedin.com/jobs/view/senior-python-developer-at-unreconciled-4501433527?position=31&pageNum=0&refId=8mdM2QZGmlZ3sUHnOk9N5w%3D%3D&trackingId=rF7l55ByP0pvkkARjplm7A%3D%3D', '2026-12-27 05:13:07', '2026-12-27 09:36:27'),
(1, '4502063162', 4, 'IT & Digital Infrastructure Engineer – Full Stack & Automation', 'full stack', 'MICROFACTORY MANUFACTURING', 'https://www.linkedin.com/company/microfactorymfg?trk=public_jobs_jserp-result_job-search-card-subtitle', 'https://media.licdn.com/dms/image/v2/D560BAQHLerZ5YjyouA/company-logo_100_100/company-logo_100_100/0/1693571029719?e=2147483647&v=beta&t=d0viKO0-fmcY9Lu8RygBvFXjR2OBHHxj-c5Ai2ULF_8', 'Ahmedabad, Gujarat, India', '2026-12-18', '1 week ago', 'https://in.linkedin.com/jobs/view/it-digital-infrastructure-engineer-%E2%80%93-full-stack-automation-at-microfactory-manufacturing-4502063162?position=30&pageNum=0&refId=RBQJcBduy0VssfmndXpl8g%3D%3D&trackingId=FACwPawpo%2F9wjNK1mMehzA%3D%3D', '2026-12-27 05:49:48', '2026-12-27 09:37:54'),
(1, '4502114627', 4, 'Fullstack AI Developer / AI Fullstack Developer', 'full stack', 'Celebal Technologies', 'https://in.linkedin.com/company/celebaltechnologies?trk=public_jobs_jserp-result_job-search-card-subtitle', 'https://media.licdn.com/dms/image/v2/D560BAQEavXcwrG200w/company-logo_100_100/B56aKXkhLBJsAI-/0/1797839262690/celebaltechnologies_logo?e=2147483647&v=beta&t=7s23ez8ocuvmJQkZxYrU02m1nWn1w_2qJJiauI6dpmE', 'Ahmedabad, Gujarat, India', '2026-12-16', '1 week ago', 'https://in.linkedin.com/jobs/view/fullstack-ai-developer-ai-fullstack-developer-at-celebal-technologies-4502114627?position=15&pageNum=0&refId=RBQJcBduy0VssfmndXpl8g%3D%3D&trackingId=rrUOQtrJKql4BWQuBaMTQA%3D%3D', '2026-12-27 05:13:07', '2026-12-27 09:37:54'),
(1, '4502511605', 2, 'Application Developer-SAP ABAP HANA', 'sde', 'IBM', 'https://www.linkedin.com/company/ibm?trk=public_jobs_jserp-result_job-search-card-subtitle', 'https://media.licdn.com/dms/image/v2/D560BAQGiz5ecgpCtkA/company-logo_100_100/company-logo_100_100/0/1688684715866/ibm_logo?e=2147483647&v=beta&t=HPSmWLOCvdPkWO1nRWwjjmCNpaCqww20rSJ4E54QtxQ', 'Ahmedabad, Gujarat, India', '2026-12-18', '1 week ago', 'https://in.linkedin.com/jobs/view/application-developer-sap-abap-hana-at-ibm-4502511605?position=60&pageNum=0&refId=8mdM2QZGmlZ3sUHnOk9N5w%3D%3D&trackingId=7aAmthP8jOuvMoOnYyQM3A%3D%3D', '2026-12-27 05:13:07', '2026-12-27 09:36:27'),
(1, '4502519351', 3, 'Growth marketing & Content Internship', 'ai intern', 'Town Plan Map', 'https://in.linkedin.com/company/town-plan-map?trk=public_jobs_jserp-result_job-search-card-subtitle', 'https://media.licdn.com/dms/image/v2/D4D0BAQH6EDnX1et-_g/company-logo_100_100/company-logo_100_100/0/1720852269185?e=2147483647&v=beta&t=FtzWDWpOmSCccScTPDufSlUWUHVm7d1sPyFObxFrjuQ', 'Ahmedabad, Gujarat, India', '2026-12-18', '1 week ago', 'https://in.linkedin.com/jobs/view/growth-marketing-content-internship-at-town-plan-map-4502519351?position=10&pageNum=0&refId=fCM03MOTFps6MsaiQIT8sA%3D%3D&trackingId=10xlW%2FJW%2B8K%2FSMS%2FEa4RyQ%3D%3D', '2026-12-27 05:09:25', '2026-12-27 09:37:07'),
(1, '4503019880', 2, 'Software Engineer- Delphi', 'sde', 'PairSoft', 'https://www.linkedin.com/company/pairsoft?trk=public_jobs_jserp-result_job-search-card-subtitle', 'https://media.licdn.com/dms/image/v2/C4D0BAQE7J9DEwEyLiw/company-logo_100_100/company-logo_100_100/0/1632067221015/pairsoft_logo?e=2147483647&v=beta&t=WTEiZwDehYyiRQtlNkkUcRexqck5jGKyAgS6CUtOZls', 'Ahmedabad, Gujarat, India', '2026-12-16', '1 week ago', 'https://in.linkedin.com/jobs/view/software-engineer-delphi-at-pairsoft-4503019880?position=46&pageNum=0&refId=8mdM2QZGmlZ3sUHnOk9N5w%3D%3D&trackingId=EL274jBPJeJG%2Fv7CoOUNHQ%3D%3D', '2026-12-27 05:13:07', '2026-12-27 09:36:27'),
(1, '4503167337', 3, 'Sales and Marketing Executive', 'ai intern', 'Techlusion', 'https://www.linkedin.com/company/techlusion?trk=public_jobs_jserp-result_job-search-card-subtitle', 'https://media.licdn.com/dms/image/v2/D4D0BAQHlBZqL9GXCQw/company-logo_100_100/company-logo_100_100/0/1734528572692/techlusion_logo?e=2147483647&v=beta&t=eKi-knBTAxcnLMdsHk-zJcDSK4lHr_tVlWuKUjZnBso', 'Ahmedabad, Gujarat, India', '2026-12-23', '3 days ago', 'https://in.linkedin.com/jobs/view/sales-and-marketing-executive-at-techlusion-4503167337?position=11&pageNum=0&refId=fCM03MOTFps6MsaiQIT8sA%3D%3D&trackingId=uTY59BI1Ip%2FA8T2MadJphQ%3D%3D', '2026-12-27 05:09:25', '2026-12-27 09:37:07'),
(1, '4503199536', 3, 'Social Media Executive', 'ai intern', 'Acuity Digital Agency', 'https://in.linkedin.com/company/acuity-digital-agency-marketing-with-clarity?trk=public_jobs_jserp-result_job-search-card-subtitle', 'https://media.licdn.com/dms/image/v2/D4D0BAQHXrxZQiOoj_A/company-logo_100_100/B4DZ.PiAyUJ8AI-/0/1784819486752/acuity_digital_agency_marketing_with_clarity_logo?e=2147483647&v=beta&t=9ommMuXNhmqYVFpCUXPLOcZ5i9JCAPozqnVjMfC1fvQ', 'Ahmedabad, Gujarat, India', '2026-12-24', '2 days ago', 'https://in.linkedin.com/jobs/view/social-media-executive-at-acuity-digital-agency-4503199536?position=12&pageNum=0&refId=vEV%2B4Bq01dbH7o7If4boqw%3D%3D&trackingId=QfszyBhPIK9gx2DkhmEgzA%3D%3D', '2026-12-27 05:09:25', '2026-12-27 05:48:38'),
(1, '4503480820', 3, 'Mobile App Developer (iOS & Android) Intern', 'ai intern', 'Jansoft Global', 'https://www.linkedin.com/company/jansoftglobal?trk=public_jobs_jserp-result_job-search-card-subtitle', 'https://media.licdn.com/dms/image/v2/D560BAQF0S9vQidtt_A/company-logo_100_100/B56ZoxS9dJG0AQ-/0/1761763645939?e=2147483647&v=beta&t=uxX2nKdd4a_-50TvAeKdwoxUuaJj98lxt3SGlk9C8wg', 'Ahmedabad, Gujarat, India', '2026-12-17', '1 week ago', 'https://in.linkedin.com/jobs/view/mobile-app-developer-ios-android-intern-at-jansoft-global-4503480820?position=13&pageNum=0&refId=fCM03MOTFps6MsaiQIT8sA%3D%3D&trackingId=mh5Hf8F3UxUwT%2FfADcnrQw%3D%3D', '2026-12-27 04:34:59', '2026-12-27 09:37:07'),
(1, '4503662729', 2, 'AI Engineer II', 'sde', 'Rekruton Global IT Services', 'https://www.linkedin.com/company/rekruton-global-it-services?trk=public_jobs_jserp-result_job-search-card-subtitle', 'https://media.licdn.com/dms/image/v2/D560BAQFmIgd470Rq9Q/company-logo_100_100/B56ZgYfNrDHcAU-/0/1752757492879/rekruton_global_it_services_logo?e=2147483647&v=beta&t=cS-lm56cMUs9FTI7jGZYJ6CPF8xz67mh8IfHUEQSYbI', 'Ahmedabad, Gujarat, India', '2026-12-21', '5 days ago', 'https://in.linkedin.com/jobs/view/ai-engineer-ii-at-rekruton-global-it-services-4503662729?position=3&pageNum=10&refId=9iXvRZBvTeYORBCAMACn0g%3D%3D&trackingId=6RVoovHHHxxB3YE13tKaHg%3D%3D', '2026-12-27 05:24:04', '2026-12-27 05:24:04'),
(1, '4503795846', 3, 'Search Engine Optimization (SEO) Internship in Ahmedabad', 'ai intern', 'E2M', 'https://www.linkedin.com/company/e2m-solutions?trk=public_jobs_jserp-result_job-search-card-subtitle', 'https://media.licdn.com/dms/image/v2/D560BAQGsDaxHOnPbVg/company-logo_100_100/B56aEhpltcHEAQ-/0/1791565913182?e=2147483647&v=beta&t=rBu0oF8y9mfCicCRCWDNYKSrwAbArPP-9IwYtsL2Nog', 'Ahmedabad, Gujarat, India', '2026-12-18', '1 week ago', 'https://in.linkedin.com/jobs/view/search-engine-optimization-seo-internship-in-ahmedabad-at-e2m-4503795846?position=4&pageNum=0&refId=fCM03MOTFps6MsaiQIT8sA%3D%3D&trackingId=KV5dD7Ia%2F%2FAORpn4ZMNLZA%3D%3D', '2026-12-27 05:09:25', '2026-12-27 09:37:07'),
(1, '4504022239', 2, 'Senior Software Engineer - Python', 'sde', 'Codal', 'https://www.linkedin.com/company/gocodal?trk=public_jobs_jserp-result_job-search-card-subtitle', 'https://media.licdn.com/dms/image/v2/D4E0BAQFHcerV9rJL6g/company-logo_100_100/B4EZo2ouLwIIAQ-/0/1761853236307/gocodal_logo?e=2147483647&v=beta&t=w4tXTbGyp9STITu4dkwDBitYo46jPnGxTYLZ4YB9bEs', 'Ahmedabad, Gujarat, India', '2026-12-21', '5 days ago', 'https://in.linkedin.com/jobs/view/senior-software-engineer-python-at-codal-4504022239?position=1&pageNum=0&refId=8mdM2QZGmlZ3sUHnOk9N5w%3D%3D&trackingId=XJVpikQTEbygPPw22BtQ3Q%3D%3D', '2026-12-27 05:13:06', '2026-12-27 09:36:27'),
(1, '4504190490', 3, 'AI & Process Automation Internship in Gandhinagar, Ahmedabad', 'ai intern', 'Technik Spirits MedTech Pvt. Ltd.', 'https://in.linkedin.com/company/technikspiritsmedtech?trk=public_jobs_jserp-result_job-search-card-subtitle', 'https://media.licdn.com/dms/image/v2/C4D0BAQHwER7BWp7aTg/company-logo_100_100/company-logo_100_100/0/1641630047736/technikspirits_logo?e=2147483647&v=beta&t=TlPa9IQUXVUZzcwbZC5HjUOal7k9Se6uS8Z_jN-mqYQ', 'Ahmedabad, Gujarat, India', '2026-12-19', '1 week ago', 'https://in.linkedin.com/jobs/view/ai-process-automation-internship-in-gandhinagar-ahmedabad-at-technik-spirits-medtech-pvt-ltd-4504190490?position=1&pageNum=0&refId=fCM03MOTFps6MsaiQIT8sA%3D%3D&trackingId=y6%2FmqoQgYlvp5g1LubVf%2FQ%3D%3D', '2026-12-27 04:34:59', '2026-12-27 09:37:07'),
(1, '4504198239', 3, 'AI & Process Automation Internship in Gandhinagar, Ahmedabad', 'ai intern', 'Technik Spirits MedTech Pvt. Ltd.', 'https://in.linkedin.com/company/technikspiritsmedtech?trk=public_jobs_jserp-result_job-search-card-subtitle', 'https://media.licdn.com/dms/image/v2/C4D0BAQHwER7BWp7aTg/company-logo_100_100/company-logo_100_100/0/1641630047736/technikspirits_logo?e=2147483647&v=beta&t=TlPa9IQUXVUZzcwbZC5HjUOal7k9Se6uS8Z_jN-mqYQ', 'Gandhinagar, Gujarat, India', '2026-12-19', '1 week ago', 'https://in.linkedin.com/jobs/view/ai-process-automation-internship-in-gandhinagar-ahmedabad-at-technik-spirits-medtech-pvt-ltd-4504198239?position=2&pageNum=0&refId=fCM03MOTFps6MsaiQIT8sA%3D%3D&trackingId=IbDC7HVzn0fNCdrD3Wzb1A%3D%3D', '2026-12-27 04:46:38', '2026-12-27 09:37:07'),
(1, '4504264525', 2, 'Dotnet Developer', 'sde', 'TM Softech', 'https://in.linkedin.com/company/tmsoftechindia?trk=public_jobs_jserp-result_job-search-card-subtitle', 'https://media.licdn.com/dms/image/v2/C4D0BAQHcyeRJ0jbb5A/company-logo_100_100/company-logo_100_100/0/1630580945203?e=2147483647&v=beta&t=Hy6bsa8UzwwhsBTQIe5Bs6lULKYnRl-aRO2vozNrJrI', 'Ahmedabad, Gujarat, India', '2026-12-25', '1 day ago', 'https://in.linkedin.com/jobs/view/dotnet-developer-at-tm-softech-4504264525?position=14&pageNum=0&refId=8mdM2QZGmlZ3sUHnOk9N5w%3D%3D&trackingId=j3JynTOUI73P4HkYl%2B1zDQ%3D%3D', '2026-12-27 05:13:07', '2026-12-27 09:36:27'),
(1, '4504294240', 2, 'Associate Software Engineer', 'sde', 'TalentRabbit', 'https://sg.linkedin.com/company/talentrabbit?trk=public_jobs_jserp-result_job-search-card-subtitle', 'https://media.licdn.com/dms/image/v2/D4D0BAQFWwP6RKr_XuQ/company-logo_100_100/B4DaEw29.MKcAI-/0/1791821078659/talentrabbit_logo?e=2147483647&v=beta&t=ngGz7zS8JqjmSdC2LTeeVuwd08TAequ0SD0cIvPnlGk', 'Ahmedabad, Gujarat, India', '2026-12-26', '1 day ago', 'https://in.linkedin.com/jobs/view/associate-software-engineer-at-talentrabbit-4504294240?position=20&pageNum=0&refId=8mdM2QZGmlZ3sUHnOk9N5w%3D%3D&trackingId=pWN5fiVypuGFB5KrybY8lQ%3D%3D', '2026-12-27 04:34:59', '2026-12-27 09:36:27'),
(1, '4504451757', 2, 'Python Engineer (PySpark & Azure) - Remote Work', 'sde', 'BairesDev', 'https://www.linkedin.com/company/bairesdev?trk=public_jobs_jserp-result_job-search-card-subtitle', 'https://media.licdn.com/dms/image/v2/D4E0BAQGNvQASzrdL_w/company-logo_100_100/company-logo_100_100/0/1687874736484/bairesdev_logo?e=2147483647&v=beta&t=O-1i-F9arEGwUjngSlvE7NWxL-mpYFwN_XZxHy0C03s', 'Ahmedabad, Gujarat, India', '2026-12-22', '4 days ago', 'https://in.linkedin.com/jobs/view/python-engineer-pyspark-azure-remote-work-at-bairesdev-4504451757?position=6&pageNum=7&refId=O6Gp%2BwtN%2Bpiw33UhfaqreA%3D%3D&trackingId=ZUFx8lYycLHgjhLTYnW3nQ%3D%3D', '2026-12-27 05:24:04', '2026-12-27 05:24:04'),
(1, '4504464674', 2, 'Senior Python Engineer (PySpark & Azure) - Remote Work', 'sde', 'BairesDev', 'https://www.linkedin.com/company/bairesdev?trk=public_jobs_jserp-result_job-search-card-subtitle', 'https://media.licdn.com/dms/image/v2/D4E0BAQGNvQASzrdL_w/company-logo_100_100/company-logo_100_100/0/1687874736484/bairesdev_logo?e=2147483647&v=beta&t=O-1i-F9arEGwUjngSlvE7NWxL-mpYFwN_XZxHy0C03s', 'Ahmedabad, Gujarat, India', '2026-12-22', '4 days ago', 'https://in.linkedin.com/jobs/view/senior-python-engineer-pyspark-azure-remote-work-at-bairesdev-4504464674?position=2&pageNum=7&refId=O6Gp%2BwtN%2Bpiw33UhfaqreA%3D%3D&trackingId=G2Bg8zEUCg%2BO5a%2FUq3jeWg%3D%3D', '2026-12-27 05:24:04', '2026-12-27 05:24:04'),
(1, '4504471654', 4, 'Tech Lead', 'full stack', 'Rempact', 'https://www.linkedin.com/company/rempact1?trk=public_jobs_jserp-result_job-search-card-subtitle', 'https://media.licdn.com/dms/image/v2/D560BAQFkRb1igKO4MA/company-logo_100_100/company-logo_100_100/0/1735735326826?e=2147483647&v=beta&t=ngTcB6RKlIa7JRsANcE3p2FNAcU-UfI0nr0lfKlBB5I', 'Ahmedabad, Gujarat, India', '2026-12-22', '4 days ago', 'https://in.linkedin.com/jobs/view/tech-lead-at-rempact-4504471654?position=36&pageNum=0&refId=RBQJcBduy0VssfmndXpl8g%3D%3D&trackingId=ZWUp9gIibXB4jn9OrWKkag%3D%3D', '2026-12-27 05:49:48', '2026-12-27 09:37:54'),
(1, '4504955932', 2, 'ERPNext Developer', 'sde', 'Technostacks', 'https://www.linkedin.com/company/technostacks?trk=public_jobs_jserp-result_job-search-card-subtitle', 'https://media.licdn.com/dms/image/v2/D4D0BAQFCGPv0ogLpWg/company-logo_100_100/company-logo_100_100/0/1735321589750/technostacks_logo?e=2147483647&v=beta&t=7q1pjZ6R-crz9sKgJmnqWXegtF8epTGtbx3pn_ePbyA', 'Ahmedabad, Gujarat, India', '2026-12-24', '2 days ago', 'https://in.linkedin.com/jobs/view/erpnext-developer-at-technostacks-4504955932?position=1&pageNum=7&refId=O6Gp%2BwtN%2Bpiw33UhfaqreA%3D%3D&trackingId=JtOHMMLSCuo5mf%2BgumZOtg%3D%3D', '2026-12-27 05:24:04', '2026-12-27 05:24:04'),
(1, '4505164598', 4, 'Full Stack Developer', 'full stack', 'Kaizenith Technologies', 'https://www.linkedin.com/company/kaizenith-technologies?trk=public_jobs_jserp-result_job-search-card-subtitle', 'https://media.licdn.com/dms/image/v2/D4D0BAQGGWTkJP7LVoQ/company-logo_100_100/B4DZqQrm8WHwAQ-/0/1763363943747/kaizenith_technologies_logo?e=2147483647&v=beta&t=0Xc4-GJotzRL2apv5MQoBMlc7fRxcNy1YL2CrEbNtkM', 'Greater Ahmedabad Area', '2026-12-22', '5 days ago', 'https://in.linkedin.com/jobs/view/full-stack-developer-at-kaizenith-technologies-4505164598?position=14&pageNum=0&refId=RBQJcBduy0VssfmndXpl8g%3D%3D&trackingId=KvCywf7QHCBPGOGCE3lpZw%3D%3D', '2026-12-27 05:13:07', '2026-12-27 09:37:54'),
(1, '4505166554', 2, 'AI Engineer', 'sde', 'Anblicks', 'https://www.linkedin.com/company/anblicks?trk=public_jobs_jserp-result_job-search-card-subtitle', 'https://media.licdn.com/dms/image/v2/D4D0BAQF5_vSwYUKovQ/company-logo_100_100/company-logo_100_100/0/1704265688243/anblicks_logo?e=2147483647&v=beta&t=CIM0YSt7fcS0PUoeAf6Yih61KYCly3aWYxrpWdw6bWc', 'Ahmedabad, Gujarat, India', '2026-12-22', '4 days ago', 'https://in.linkedin.com/jobs/view/ai-engineer-at-anblicks-4505166554?position=1&pageNum=10&refId=9iXvRZBvTeYORBCAMACn0g%3D%3D&trackingId=HwZLwHhDUtSb8yK9NerAWg%3D%3D', '2026-12-27 05:24:04', '2026-12-27 05:24:04'),
(1, '4505171034', 4, 'Senior Software Engineer', 'full stack', 'Tipsons Group', 'https://in.linkedin.com/company/tipsons-financial-services-limited?trk=public_jobs_jserp-result_job-search-card-subtitle', 'https://media.licdn.com/dms/image/v2/C4E0BAQEHpKzhbQQ-3Q/company-logo_100_100/company-logo_100_100/0/1630626274182/tipsons_financial_services_limited_logo?e=2147483647&v=beta&t=3iqsJya5ZnQhkdn_WgngxDpZZjIutwgAYLu7uf4bGlg', 'Ahmedabad, Gujarat, India', '2026-12-22', '5 days ago', 'https://in.linkedin.com/jobs/view/senior-software-engineer-at-tipsons-group-4505171034?position=42&pageNum=0&refId=RBQJcBduy0VssfmndXpl8g%3D%3D&trackingId=wWlBN5WXAfqeTW1kHc5rVg%3D%3D', '2026-12-27 05:13:07', '2026-12-27 09:37:54'),
(1, '4505172457', 2, 'Frontend Developer Intern', 'sde intern', 'Kaizenith Technologies', 'https://www.linkedin.com/company/kaizenith-technologies?trk=public_jobs_jserp-result_job-search-card-subtitle', 'https://media.licdn.com/dms/image/v2/D4D0BAQGGWTkJP7LVoQ/company-logo_100_100/B4DZqQrm8WHwAQ-/0/1763363943747/kaizenith_technologies_logo?e=2147483647&v=beta&t=0Xc4-GJotzRL2apv5MQoBMlc7fRxcNy1YL2CrEbNtkM', 'Greater Ahmedabad Area', '2026-12-22', '4 days ago', 'https://in.linkedin.com/jobs/view/frontend-developer-intern-at-kaizenith-technologies-4505172457?position=5&pageNum=0&refId=fqhw%2FCgMS0%2BxH%2F2CuZrjDQ%3D%3D&trackingId=rJHKb1zMlVvHHke%2FuTm0Sg%3D%3D', '2026-12-27 04:34:59', '2026-12-27 04:57:26'),
(1, '4505500016', 2, 'Backend Developer (Fresher)', 'sde', 'MailerMen', 'https://www.linkedin.com/company/mailermens?trk=public_jobs_jserp-result_job-search-card-subtitle', 'https://media.licdn.com/dms/image/v2/D4D0BAQFm7QHR6SCGDw/company-logo_100_100/B4DaBuWY_WIgAI-/0/1788557758646?e=2147483647&v=beta&t=B2w3pK-LOYGdka494QrPv8pn8bOfpREw9MZTqKzSWL8', 'Ahmedabad, Gujarat, India', '2026-12-26', '22 hours ago', 'https://in.linkedin.com/jobs/view/backend-developer-fresher-at-mailermen-4505500016?position=25&pageNum=0&refId=8mdM2QZGmlZ3sUHnOk9N5w%3D%3D&trackingId=EdFpZkK0lihFO654Jgc4tQ%3D%3D', '2026-12-27 04:34:59', '2026-12-27 09:36:27'),
(1, '4505901837', 4, 'Java Full Stack Developer', 'full stack', 'Apexon', 'https://www.linkedin.com/company/apexon?trk=public_jobs_jserp-result_job-search-card-subtitle', 'https://media.licdn.com/dms/image/v2/C560BAQHehBd-C9n-AQ/company-logo_100_100/company-logo_100_100/0/1658434447598/apexon_logo?e=2147483647&v=beta&t=rY-hbkwT2d1CSCTFW1NLLiJNqcZm44piZJ9b3ZmXLvw', 'Ahmedabad, Gujarat, India', '2026-12-24', '2 days ago', 'https://in.linkedin.com/jobs/view/java-full-stack-developer-at-apexon-4505901837?position=39&pageNum=0&refId=RBQJcBduy0VssfmndXpl8g%3D%3D&trackingId=BNW4sHZthy%2FZGCTGdqHIDw%3D%3D', '2026-12-27 05:13:07', '2026-12-27 09:37:54'),
(1, '4505946950', 4, 'Senior Full Stack Developer', 'full stack', 'Weekday AI (YC W21)', 'https://www.linkedin.com/company/weekdayjobs?trk=public_jobs_jserp-result_job-search-card-subtitle', 'https://media.licdn.com/dms/image/v2/D4E0BAQGLZRp_iyw03g/company-logo_100_100/B4EaJGRTjLIYAM-/0/1796475271958/weekdayjobs_logo?e=2147483647&v=beta&t=YGFGuoI52XcuFsD_CWqgSjTVhpWHTcItmOjPCQvcevY', 'Ahmedabad, Gujarat, India', '2026-12-23', '3 days ago', 'https://in.linkedin.com/jobs/view/senior-full-stack-developer-at-weekday-ai-yc-w21-4505946950?position=13&pageNum=0&refId=RBQJcBduy0VssfmndXpl8g%3D%3D&trackingId=VGMhUu%2FMwDjtkC%2F%2BkJxd2A%3D%3D', '2026-12-27 05:24:04', '2026-12-27 09:37:54');

-- --------------------------------------------------------

--
-- Table structure for table `blocked_emails`
--

CREATE TABLE `blocked_emails` (
  `email` varchar(255) NOT NULL,
  `reason` varchar(500) DEFAULT '',
  `blocked_at` timestamp NOT NULL DEFAULT current_timestamp()
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- --------------------------------------------------------

--
-- Table structure for table `education`
--

CREATE TABLE `education` (
  `user_id` int(11) NOT NULL,
  `edu_school` varchar(200) DEFAULT NULL,
  `edu_degree` varchar(120) DEFAULT NULL,
  `edu_field_of_study` varchar(150) DEFAULT NULL,
  `edu_start_date` date DEFAULT NULL,
  `edu_end_date` date DEFAULT NULL,
  `edu_grade` varchar(50) DEFAULT NULL,
  `created_at` timestamp NOT NULL DEFAULT current_timestamp()
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- Dumping data for table `education`
--

INSERT INTO `education` (`user_id`, `edu_school`, `edu_degree`, `edu_field_of_study`, `edu_start_date`, `edu_end_date`, `edu_grade`, `created_at`) VALUES
(1, 'loke jagruti kendra university', 'B tect', 'computer engineering', '2026-02-01', '2026-08-01', '8.9', '2026-12-26 10:02:39');

-- --------------------------------------------------------

--
-- Table structure for table `experience`
--

CREATE TABLE `experience` (
  `user_id` int(11) NOT NULL,
  `exp_job_title` varchar(150) DEFAULT NULL,
  `exp_organization` varchar(200) DEFAULT NULL,
  `exp_location` varchar(150) DEFAULT NULL,
  `exp_start_date` date DEFAULT NULL,
  `exp_end_date` date DEFAULT NULL,
  `exp_is_current` tinyint(1) DEFAULT 0,
  `exp_description` text DEFAULT NULL,
  `created_at` timestamp NOT NULL DEFAULT current_timestamp()
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- Dumping data for table `experience`
--

INSERT INTO `experience` (`user_id`, `exp_job_title`, `exp_organization`, `exp_location`, `exp_start_date`, `exp_end_date`, `exp_is_current`, `exp_description`, `created_at`) VALUES
(1, 'sde inter', 'google', 'london', '2026-07-01', NULL, 1, '', '2026-12-26 10:01:31'),
(1, 'ai inter', 'google', 'london', '2026-08-01', NULL, 1, '', '2026-12-26 10:01:58');

-- --------------------------------------------------------

--
-- Table structure for table `languages`
--

CREATE TABLE `languages` (
  `user_id` int(11) NOT NULL,
  `language_name` varchar(80) DEFAULT NULL,
  `language_proficiency` varchar(40) DEFAULT NULL,
  `created_at` timestamp NOT NULL DEFAULT current_timestamp()
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- Dumping data for table `languages`
--

INSERT INTO `languages` (`user_id`, `language_name`, `language_proficiency`, `created_at`) VALUES
(1, 'hindi', 'Professional Working', '2026-12-26 10:03:46'),
(1, 'english', 'Elementary', '2026-12-26 10:03:56');

-- --------------------------------------------------------

--
-- Table structure for table `profiles`
--

CREATE TABLE `profiles` (
  `user_id` int(11) NOT NULL,
  `full_name` varchar(120) DEFAULT NULL,
  `email` varchar(255) DEFAULT NULL,
  `phone_number` varchar(30) DEFAULT NULL,
  `location` varchar(150) DEFAULT NULL,
  `professional_headline` varchar(200) DEFAULT NULL,
  `about_me` text DEFAULT NULL,
  `profile_image_path` varchar(500) DEFAULT NULL,
  `created_at` timestamp NOT NULL DEFAULT current_timestamp(),
  `updated_at` timestamp NOT NULL DEFAULT current_timestamp() ON UPDATE current_timestamp()
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- Dumping data for table `profiles`
--

INSERT INTO `profiles` (`user_id`, `full_name`, `email`, `phone_number`, `location`, `professional_headline`, `about_me`, `profile_image_path`, `created_at`, `updated_at`) VALUES
(1, 'Het jiyani', 'hetjiyani24@gmail.com', '+919023255320', 'Ahmedabad, Gujarat', 'Aspiring AI / ML Engineer', 'i am a computer engineer', '/uploads/profile_images/537aec1768e7433cb1dc0ba7ea955d66.jpeg', '2026-12-26 09:59:37', '2026-12-27 03:28:52');

-- --------------------------------------------------------

--
-- Table structure for table `resumes`
--

CREATE TABLE `resumes` (
  `user_id` int(11) NOT NULL,
  `resume_image_path` varchar(500) DEFAULT NULL,
  `resume_file_name` varchar(255) DEFAULT NULL,
  `resume_mime_type` varchar(50) DEFAULT NULL,
  `resume_uploaded_at` timestamp NOT NULL DEFAULT current_timestamp(),
  `resume_extracted_data` longtext CHARACTER SET utf8mb4 COLLATE utf8mb4_bin DEFAULT NULL CHECK (json_valid(`resume_extracted_data`)),
  `created_at` timestamp NOT NULL DEFAULT current_timestamp()
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- Dumping data for table `resumes`
--

INSERT INTO `resumes` (`user_id`, `resume_image_path`, `resume_file_name`, `resume_mime_type`, `resume_uploaded_at`, `resume_extracted_data`, `created_at`) VALUES
(1, '/uploads/resumes/2047098974cb4a14aa290cd14ede4c3f.png', 'het_jiyani_resume.png', 'image/png', '2026-12-26 17:08:05', '{\"resume_valid\": true, \"rejection_reason\": \"\", \"overall_score\": 88, \"score_breakdown\": {\"file_format_and_parsing\": {\"score\": 20, \"max\": 25, \"feedback\": \"Clean layout with clear section headings and good visual hierarchy. However, the use of icons and decorative elements (like trophy and LeetCode logo) may slightly hinder ATS parsing compared to a minimalist text-based format.\"}, \"work_experience\": {\"score\": 15, \"max\": 20, \"feedback\": \"No formal work experience listed. Projects are described well but lack quantifiable metrics (e.g., \'reduced load time by X%\'). For a fresher, this is acceptable, but adding measurable outcomes would strengthen the section.\"}, \"skills\": {\"score\": 14, \"max\": 15, \"feedback\": \"Strong technical skill set including Java, Python, SQL, and web technologies. Well-organized into categories. Could benefit from adding specific frameworks (e.g., Spring Boot, Django) or libraries to show depth.\"}, \"summary_or_objective\": {\"score\": 15, \"max\": 15, \"feedback\": \"Clear and concise professional summary that highlights key skills and interests. Effectively positions the candidate as a motivated Computer Engineering student interested in SDE roles.\"}, \"education\": {\"score\": 9, \"max\": 10, \"feedback\": \"Includes degree, institution, location, expected graduation date, and CGPA. Missing university website URL or accreditation details, which could add credibility.\"}, \"contact_details\": {\"score\": 10, \"max\": 10, \"feedback\": \"Complete contact information including email, phone, LinkedIn, GitHub, and location. All essential elements are present and properly formatted.\"}, \"language_and_consistency\": {\"score\": 5, \"max\": 5, \"feedback\": \"Excellent grammar, spelling, and consistent formatting throughout. Bullet points are uniform; dates and titles are aligned correctly.\"}}, \"matched_keywords\": [\"Java\", \"Python\", \"JavaScript\", \"HTML5\", \"CSS3\", \"Bootstrap\", \"SQL\", \"MySQL\", \"Object-Oriented Programming\", \"Data Structures and Algorithms\", \"Software Development\", \"Artificial Intelligence\", \"Machine Learning\", \"Backend Development\", \"Computer Engineering\"], \"missing_keywords\": [\"Git\", \"GitHub\", \"VS Code\", \"LeetCode\", \"Hackathon\", \"Rank 5\", \"Top 10 in FEE\", \"115+ problems solved\"], \"strengths\": [\"Strong alignment with target role (SDE) through relevant tech stack and project focus.\", \"Clear demonstration of problem-solving ability via LeetCode achievements and hackathon participation.\", \"Well-structured resume with professional tone and complete contact details.\", \"Effective use of projects to showcase AI and web development capabilities.\"], \"improvements\": [{\"priority\": \"High\", \"title\": \"Add Quantifiable Metrics to Projects\", \"detail\": \"Enhance project descriptions by including measurable outcomes (e.g., \'Improved user engagement by 30%\' or \'Reduced API latency by 200ms\') to demonstrate impact.\"}, {\"priority\": \"Medium\", \"title\": \"Include Specific Frameworks and Libraries\", \"detail\": \"Expand technical skills section with concrete tools used (e.g., Spring Boot, Flask, React) to show practical application beyond core concepts.\"}, {\"priority\": \"Low\", \"title\": \"Minimize Decorative Elements for ATS Compatibility\", \"detail\": \"Remove non-text graphics like trophies and logos to ensure better parsing by automated systems.\"}], \"summary_feedback\": \"This is a strong, well-structured resume for an entry-level Software Developer role. The candidate effectively highlights relevant technical skills, academic achievements, and project experience with clear formatting and professional tone. To stand out further, adding quantifiable results to projects and including specific frameworks would enhance credibility and ATS compatibility.\", \"model\": \"qwen3.5:4b\", \"analyzed_at\": \"2026-12-27 09:04\", \"target_role\": \"sde\"}', '2026-12-26 10:10:06');

-- --------------------------------------------------------

--
-- Table structure for table `skills`
--

CREATE TABLE `skills` (
  `user_id` int(11) NOT NULL,
  `skill_name` varchar(100) DEFAULT NULL,
  `skill_level` varchar(30) DEFAULT NULL,
  `created_at` timestamp NOT NULL DEFAULT current_timestamp()
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- Dumping data for table `skills`
--

INSERT INTO `skills` (`user_id`, `skill_name`, `skill_level`, `created_at`) VALUES
(1, 'java', 'Intermediate', '2026-12-26 10:02:59'),
(1, 'git', 'Intermediate', '2026-12-26 10:03:03');

-- --------------------------------------------------------

--
-- Table structure for table `users`
--

CREATE TABLE `users` (
  `user_id` int(11) NOT NULL,
  `email` varchar(255) NOT NULL,
  `password` varchar(255) NOT NULL,
  `created_at` timestamp NOT NULL DEFAULT current_timestamp(),
  `updated_at` timestamp NOT NULL DEFAULT current_timestamp() ON UPDATE current_timestamp()
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- Dumping data for table `users`
--

INSERT INTO `users` (`user_id`, `email`, `password`, `created_at`, `updated_at`) VALUES
(1, 'hetjiyani24@gmail.com', '123456', '2026-12-26 09:59:37', '2026-12-26 09:59:37');

-- --------------------------------------------------------

--
-- Table structure for table `user_activity_logs`
--

CREATE TABLE `user_activity_logs` (
  `activity_id` int(11) NOT NULL,
  `user_id` int(11) NOT NULL,
  `action` varchar(120) NOT NULL,
  `page_path` varchar(255) DEFAULT '',
  `created_at` timestamp NOT NULL DEFAULT current_timestamp()
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

--
-- Dumping data for table `user_activity_logs`
--

INSERT INTO `user_activity_logs` (`activity_id`, `user_id`, `action`, `page_path`, `created_at`) VALUES
(6, 1, 'Signed in', '/login', '2026-12-27 09:36:36'),
(7, 1, 'Opened /dashboard', '/dashboard', '2026-12-27 09:36:36'),
(8, 1, 'Opened /profile', '/profile', '2026-12-27 09:36:50'),
(9, 1, 'Opened /resume', '/resume', '2026-12-27 09:37:17'),
(10, 1, 'Opened /jobs', '/jobs', '2026-12-27 09:37:27'),
(11, 1, 'Opened /roadmap', '/roadmap', '2026-12-27 09:37:44'),
(12, 1, 'Opened /dashboard', '/dashboard', '2026-12-27 09:40:30'),
(13, 1, 'Opened /dashboard', '/dashboard', '2026-12-27 09:52:02'),
(14, 1, 'Opened /dashboard', '/dashboard', '2026-12-27 09:52:15'),
(15, 1, 'Opened /dashboard', '/dashboard', '2026-12-27 09:56:49'),
(16, 1, 'Opened /dashboard', '/dashboard', '2026-12-27 09:59:05'),
(17, 1, 'Opened /dashboard', '/dashboard', '2026-12-27 09:59:07'),
(18, 1, 'Opened /dashboard', '/dashboard', '2026-12-27 09:59:07'),
(19, 1, 'Opened /dashboard', '/dashboard', '2026-12-27 09:59:07'),
(20, 1, 'Opened /profile', '/profile', '2026-12-27 09:59:10'),
(21, 1, 'Opened /dashboard', '/dashboard', '2026-12-27 09:59:11'),
(22, 1, 'Opened /profile', '/profile', '2026-12-27 09:59:29'),
(23, 1, 'Opened /resume', '/resume', '2026-12-27 09:59:31'),
(24, 1, 'Opened /resume', '/resume', '2026-12-27 10:05:07'),
(25, 1, 'Opened /dashboard', '/dashboard', '2026-12-27 10:05:14'),
(26, 1, 'Opened /dashboard', '/dashboard', '2026-12-27 10:06:25'),
(27, 1, 'Opened /resume', '/resume', '2026-12-27 10:06:35'),
(28, 1, 'Opened /jobs', '/jobs', '2026-12-27 10:06:36'),
(29, 1, 'Opened /dashboard', '/dashboard', '2026-12-27 10:06:38'),
(30, 1, 'Opened /resume', '/resume', '2026-12-27 10:06:46'),
(31, 1, 'Opened /jobs', '/jobs', '2026-12-27 10:06:50'),
(32, 1, 'Opened /roadmap', '/roadmap', '2026-12-27 10:06:51'),
(33, 1, 'Opened /dashboard', '/dashboard', '2026-12-27 10:06:55'),
(34, 1, 'Opened /agent', '/agent', '2026-12-27 10:06:58'),
(35, 1, 'Opened /roadmap', '/roadmap', '2026-12-27 10:09:06'),
(36, 1, 'Opened /jobs', '/jobs', '2026-12-27 10:09:11'),
(37, 1, 'Opened /profile', '/profile', '2026-12-27 10:09:22'),
(38, 1, 'Opened /resume', '/resume', '2026-12-27 10:09:24'),
(39, 1, 'Opened /jobs', '/jobs', '2026-12-27 10:10:38'),
(40, 1, 'Opened /roadmap', '/roadmap', '2026-12-27 10:10:46'),
(41, 1, 'Opened /dashboard', '/dashboard', '2026-12-27 10:10:51'),
(42, 1, 'Opened /dashboard', '/dashboard', '2026-12-27 10:10:56'),
(43, 1, 'Opened /agent', '/agent', '2026-12-27 10:10:58'),
(44, 1, 'Opened /agent', '/agent', '2026-12-27 10:12:41'),
(45, 1, 'Opened /resume', '/resume', '2026-12-27 10:12:46'),
(46, 1, 'Opened /profile', '/profile', '2026-12-27 10:12:50'),
(47, 1, 'Opened /dashboard', '/dashboard', '2026-12-27 10:12:52'),
(48, 1, 'Opened /jobs', '/jobs', '2026-12-27 10:12:55'),
(49, 1, 'Opened /jobs', '/jobs', '2026-12-27 10:14:13'),
(50, 1, 'Opened /resume', '/resume', '2026-12-27 10:14:17'),
(51, 1, 'Opened /dashboard', '/dashboard', '2026-12-27 10:14:30'),
(52, 1, 'Opened /agent', '/agent', '2026-12-27 10:14:32'),
(53, 1, 'Opened /profile', '/profile', '2026-12-27 10:14:41'),
(54, 1, 'Opened /resume', '/resume', '2026-12-27 10:14:42'),
(55, 1, 'Opened /jobs', '/jobs', '2026-12-27 10:14:44');

-- --------------------------------------------------------

--
-- Table structure for table `user_sessions`
--

CREATE TABLE `user_sessions` (
  `user_id` int(11) NOT NULL,
  `total_seconds` bigint(20) DEFAULT 0,
  `today_seconds` int(11) DEFAULT 0,
  `today_date` date DEFAULT NULL,
  `last_page` varchar(255) DEFAULT '',
  `last_seen_at` datetime DEFAULT NULL,
  `login_count` int(11) DEFAULT 0,
  `last_login_at` datetime DEFAULT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

--
-- Dumping data for table `user_sessions`
--

INSERT INTO `user_sessions` (`user_id`, `total_seconds`, `today_seconds`, `today_date`, `last_page`, `last_seen_at`, `login_count`, `last_login_at`) VALUES
(1, 390, 390, '2026-12-27', '/jobs', '2026-12-27 15:45:44', 1, '2026-12-27 15:06:36');

-- --------------------------------------------------------

--
-- Table structure for table `user_status`
--

CREATE TABLE `user_status` (
  `user_id` int(11) NOT NULL,
  `is_suspended` tinyint(1) DEFAULT 0,
  `suspend_reason` varchar(500) DEFAULT '',
  `suspended_at` datetime DEFAULT NULL,
  `updated_at` timestamp NOT NULL DEFAULT current_timestamp() ON UPDATE current_timestamp()
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

--
-- Indexes for dumped tables
--

--
-- Indexes for table `admin_accounts`
--
ALTER TABLE `admin_accounts`
  ADD PRIMARY KEY (`admin_id`),
  ADD UNIQUE KEY `email` (`email`);

--
-- Indexes for table `admin_notifications`
--
ALTER TABLE `admin_notifications`
  ADD PRIMARY KEY (`notif_id`),
  ADD KEY `idx_admin_notif_user_time` (`user_id`,`is_read`,`created_at`);

--
-- Indexes for table `agent_notifications`
--
ALTER TABLE `agent_notifications`
  ADD PRIMARY KEY (`notification_id`),
  ADD UNIQUE KEY `uq_agent_user_job` (`user_id`,`job_id`),
  ADD KEY `idx_agent_notif_user_read` (`user_id`,`is_read`,`created_at`),
  ADD KEY `fk_agent_notif_rule_id` (`rule_id`);

--
-- Indexes for table `agent_rules`
--
ALTER TABLE `agent_rules`
  ADD PRIMARY KEY (`rule_id`),
  ADD KEY `idx_agent_rules_user_id` (`user_id`),
  ADD KEY `idx_agent_rules_due` (`is_active`,`next_run_at`);

--
-- Indexes for table `agent_user_jobs`
--
ALTER TABLE `agent_user_jobs`
  ADD PRIMARY KEY (`user_id`,`job_id`),
  ADD KEY `idx_agent_user_jobs_found` (`user_id`,`found_at`),
  ADD KEY `fk_agent_user_jobs_rule_id` (`rule_id`);

--
-- Indexes for table `blocked_emails`
--
ALTER TABLE `blocked_emails`
  ADD PRIMARY KEY (`email`);

--
-- Indexes for table `education`
--
ALTER TABLE `education`
  ADD KEY `user_id` (`user_id`);

--
-- Indexes for table `experience`
--
ALTER TABLE `experience`
  ADD KEY `user_id` (`user_id`);

--
-- Indexes for table `languages`
--
ALTER TABLE `languages`
  ADD KEY `user_id` (`user_id`);

--
-- Indexes for table `profiles`
--
ALTER TABLE `profiles`
  ADD PRIMARY KEY (`user_id`);

--
-- Indexes for table `resumes`
--
ALTER TABLE `resumes`
  ADD UNIQUE KEY `uq_resumes_user_id` (`user_id`);

--
-- Indexes for table `skills`
--
ALTER TABLE `skills`
  ADD KEY `user_id` (`user_id`);

--
-- Indexes for table `users`
--
ALTER TABLE `users`
  ADD PRIMARY KEY (`user_id`),
  ADD UNIQUE KEY `email` (`email`);

--
-- Indexes for table `user_activity_logs`
--
ALTER TABLE `user_activity_logs`
  ADD PRIMARY KEY (`activity_id`),
  ADD KEY `idx_user_activity_user_time` (`user_id`,`created_at`);

--
-- Indexes for table `user_sessions`
--
ALTER TABLE `user_sessions`
  ADD PRIMARY KEY (`user_id`);

--
-- Indexes for table `user_status`
--
ALTER TABLE `user_status`
  ADD PRIMARY KEY (`user_id`);

--
-- AUTO_INCREMENT for dumped tables
--

--
-- AUTO_INCREMENT for table `admin_accounts`
--
ALTER TABLE `admin_accounts`
  MODIFY `admin_id` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=2;

--
-- AUTO_INCREMENT for table `admin_notifications`
--
ALTER TABLE `admin_notifications`
  MODIFY `notif_id` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=5;

--
-- AUTO_INCREMENT for table `agent_notifications`
--
ALTER TABLE `agent_notifications`
  MODIFY `notification_id` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=695;

--
-- AUTO_INCREMENT for table `agent_rules`
--
ALTER TABLE `agent_rules`
  MODIFY `rule_id` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=5;

--
-- AUTO_INCREMENT for table `users`
--
ALTER TABLE `users`
  MODIFY `user_id` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=5;

--
-- AUTO_INCREMENT for table `user_activity_logs`
--
ALTER TABLE `user_activity_logs`
  MODIFY `activity_id` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=56;

--
-- Constraints for dumped tables
--

--
-- Constraints for table `admin_notifications`
--
ALTER TABLE `admin_notifications`
  ADD CONSTRAINT `fk_admin_notif_user_id` FOREIGN KEY (`user_id`) REFERENCES `users` (`user_id`) ON DELETE CASCADE;

--
-- Constraints for table `agent_notifications`
--
ALTER TABLE `agent_notifications`
  ADD CONSTRAINT `fk_agent_notif_rule_id` FOREIGN KEY (`rule_id`) REFERENCES `agent_rules` (`rule_id`) ON DELETE SET NULL,
  ADD CONSTRAINT `fk_agent_notif_user_id` FOREIGN KEY (`user_id`) REFERENCES `users` (`user_id`) ON DELETE CASCADE;

--
-- Constraints for table `agent_rules`
--
ALTER TABLE `agent_rules`
  ADD CONSTRAINT `fk_agent_rules_user_id` FOREIGN KEY (`user_id`) REFERENCES `users` (`user_id`) ON DELETE CASCADE;

--
-- Constraints for table `agent_user_jobs`
--
ALTER TABLE `agent_user_jobs`
  ADD CONSTRAINT `fk_agent_user_jobs_rule_id` FOREIGN KEY (`rule_id`) REFERENCES `agent_rules` (`rule_id`) ON DELETE SET NULL,
  ADD CONSTRAINT `fk_agent_user_jobs_user_id` FOREIGN KEY (`user_id`) REFERENCES `users` (`user_id`) ON DELETE CASCADE;

--
-- Constraints for table `education`
--
ALTER TABLE `education`
  ADD CONSTRAINT `education_ibfk_1` FOREIGN KEY (`user_id`) REFERENCES `users` (`user_id`) ON DELETE CASCADE;

--
-- Constraints for table `experience`
--
ALTER TABLE `experience`
  ADD CONSTRAINT `experience_ibfk_1` FOREIGN KEY (`user_id`) REFERENCES `users` (`user_id`) ON DELETE CASCADE;

--
-- Constraints for table `languages`
--
ALTER TABLE `languages`
  ADD CONSTRAINT `languages_ibfk_1` FOREIGN KEY (`user_id`) REFERENCES `users` (`user_id`) ON DELETE CASCADE;

--
-- Constraints for table `profiles`
--
ALTER TABLE `profiles`
  ADD CONSTRAINT `profiles_ibfk_1` FOREIGN KEY (`user_id`) REFERENCES `users` (`user_id`) ON DELETE CASCADE;

--
-- Constraints for table `resumes`
--
ALTER TABLE `resumes`
  ADD CONSTRAINT `resumes_ibfk_1` FOREIGN KEY (`user_id`) REFERENCES `users` (`user_id`) ON DELETE CASCADE;

--
-- Constraints for table `skills`
--
ALTER TABLE `skills`
  ADD CONSTRAINT `skills_ibfk_1` FOREIGN KEY (`user_id`) REFERENCES `users` (`user_id`) ON DELETE CASCADE;

--
-- Constraints for table `user_activity_logs`
--
ALTER TABLE `user_activity_logs`
  ADD CONSTRAINT `fk_user_activity_user_id` FOREIGN KEY (`user_id`) REFERENCES `users` (`user_id`) ON DELETE CASCADE;

--
-- Constraints for table `user_sessions`
--
ALTER TABLE `user_sessions`
  ADD CONSTRAINT `fk_user_sessions_user_id` FOREIGN KEY (`user_id`) REFERENCES `users` (`user_id`) ON DELETE CASCADE;

--
-- Constraints for table `user_status`
--
ALTER TABLE `user_status`
  ADD CONSTRAINT `fk_user_status_user_id` FOREIGN KEY (`user_id`) REFERENCES `users` (`user_id`) ON DELETE CASCADE;
COMMIT;

/*!40101 SET CHARACTER_SET_CLIENT=@OLD_CHARACTER_SET_CLIENT */;
/*!40101 SET CHARACTER_SET_RESULTS=@OLD_CHARACTER_SET_RESULTS */;
/*!40101 SET COLLATION_CONNECTION=@OLD_COLLATION_CONNECTION */;
