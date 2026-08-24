/*
SQLyog Community v13.1.1 (64 bit)
MySQL - 5.5.29 : Database - student_db
*********************************************************************
*/

/*!40101 SET NAMES utf8 */;

/*!40101 SET SQL_MODE=''*/;

/*!40014 SET @OLD_UNIQUE_CHECKS=@@UNIQUE_CHECKS, UNIQUE_CHECKS=0 */;
/*!40014 SET @OLD_FOREIGN_KEY_CHECKS=@@FOREIGN_KEY_CHECKS, FOREIGN_KEY_CHECKS=0 */;
/*!40101 SET @OLD_SQL_MODE=@@SQL_MODE, SQL_MODE='NO_AUTO_VALUE_ON_ZERO' */;
/*!40111 SET @OLD_SQL_NOTES=@@SQL_NOTES, SQL_NOTES=0 */;
CREATE DATABASE /*!32312 IF NOT EXISTS*/`student_db` /*!40100 DEFAULT CHARACTER SET latin1 */;

USE `student_db`;

/*Table structure for table `admin` */

DROP TABLE IF EXISTS `admin`;

CREATE TABLE `admin` (
  `username` varchar(50) NOT NULL,
  `password` varchar(255) NOT NULL,
  PRIMARY KEY (`username`)
) ENGINE=InnoDB DEFAULT CHARSET=latin1;

/*Data for the table `admin` */

insert  into `admin`(`username`,`password`) values 
('admin','8c6976e5b5410415bde908bd4dee15dfb167a9c873fc4bb8a81f6f2ab448a918');

/*Table structure for table `student_data` */

DROP TABLE IF EXISTS `student_data`;

CREATE TABLE `student_data` (
  `student_id` varchar(20) DEFAULT NULL,
  `attendance` float NOT NULL,
  `performance` varchar(100) NOT NULL,
  KEY `student_id` (`student_id`),
  CONSTRAINT `student_data_ibfk_1` FOREIGN KEY (`student_id`) REFERENCES `students` (`student_id`) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=latin1;

/*Data for the table `student_data` */

insert  into `student_data`(`student_id`,`attendance`,`performance`) values 
('111',90,'1');

/*Table structure for table `student_predictions` */

DROP TABLE IF EXISTS `student_predictions`;

CREATE TABLE `student_predictions` (
  `student_id` varchar(20) DEFAULT NULL,
  `predicted_gpa` float NOT NULL,
  KEY `student_id` (`student_id`),
  CONSTRAINT `student_predictions_ibfk_1` FOREIGN KEY (`student_id`) REFERENCES `students` (`student_id`) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=latin1;

/*Data for the table `student_predictions` */

/*Table structure for table `student_progress` */

DROP TABLE IF EXISTS `student_progress`;

CREATE TABLE `student_progress` (
  `student_id` varchar(20) DEFAULT NULL,
  `subject` varchar(100) NOT NULL,
  `marks` float NOT NULL,
  KEY `student_id` (`student_id`),
  CONSTRAINT `student_progress_ibfk_1` FOREIGN KEY (`student_id`) REFERENCES `students` (`student_id`) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=latin1;

/*Data for the table `student_progress` */

/*Table structure for table `students` */

DROP TABLE IF EXISTS `students`;

CREATE TABLE `students` (
  `student_id` varchar(20) NOT NULL,
  `password` varchar(255) NOT NULL,
  `full_name` varchar(100) NOT NULL,
  `date_of_birth` date NOT NULL,
  `gender` enum('Male','Female','Other') NOT NULL,
  `email` varchar(100) NOT NULL,
  `phone_number` varchar(15) NOT NULL,
  `branch` varchar(50) NOT NULL,
  PRIMARY KEY (`student_id`),
  UNIQUE KEY `email` (`email`)
) ENGINE=InnoDB DEFAULT CHARSET=latin1;

/*Data for the table `students` */

insert  into `students`(`student_id`,`password`,`full_name`,`date_of_birth`,`gender`,`email`,`phone_number`,`branch`) values 
('1','pbkdf2:sha256:260000$NDHEbwNLJuLK8JT9$336cb69309df0fc433aa00a5693372fa024e1d544a9ddaf89faa7f00a0532b52','ramu','1993-03-23','Male','ramu@gmail.com','6787654567','ECE'),
('111','pbkdf2:sha256:260000$jNav92evuKYrCgO0$fe2f4610a88b78c2753ff71be53df44d31096909f49ac358c8cc166019885c52','aravind','1990-05-11','Male','aravind@gmail.com','6787654567','CSE'),
('2','pbkdf2:sha256:260000$AeQbR1yj1GaPBcqQ$20fed4b25a34297fa47e97d74aab989f96fc51035fdb3847dd1bef02f1a14db9','venkat','1983-03-29','Male','venkat@gmail.com','9876467656','CSE');

/*!40101 SET SQL_MODE=@OLD_SQL_MODE */;
/*!40014 SET FOREIGN_KEY_CHECKS=@OLD_FOREIGN_KEY_CHECKS */;
/*!40014 SET UNIQUE_CHECKS=@OLD_UNIQUE_CHECKS */;
/*!40111 SET SQL_NOTES=@OLD_SQL_NOTES */;
