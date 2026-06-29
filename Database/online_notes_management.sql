-- phpMyAdmin SQL Dump
-- version 3.4.5
-- http://www.phpmyadmin.net
--
-- Host: localhost
-- Generation Time: Jun 29, 2026 at 11:01 AM
-- Server version: 5.5.16
-- PHP Version: 5.3.8

SET SQL_MODE="NO_AUTO_VALUE_ON_ZERO";
SET time_zone = "+00:00";


/*!40101 SET @OLD_CHARACTER_SET_CLIENT=@@CHARACTER_SET_CLIENT */;
/*!40101 SET @OLD_CHARACTER_SET_RESULTS=@@CHARACTER_SET_RESULTS */;
/*!40101 SET @OLD_COLLATION_CONNECTION=@@COLLATION_CONNECTION */;
/*!40101 SET NAMES utf8 */;

--
-- Database: `online_notes_management`
--

-- --------------------------------------------------------

--
-- Table structure for table `users`
--

CREATE TABLE IF NOT EXISTS `users` (
  `id` int(11) NOT NULL AUTO_INCREMENT,
  `username` varchar(100) NOT NULL,
  `email` varchar(100) NOT NULL,
  `password` varchar(255) NOT NULL,
  `picture` text,
  `phone` varchar(20) DEFAULT NULL,
  `cnic` varchar(50) DEFAULT NULL,
  `role` enum('user','admin') DEFAULT 'user',
  `created_at` timestamp NOT NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (`id`),
  UNIQUE KEY `username` (`username`),
  UNIQUE KEY `email` (`email`)
) ENGINE=InnoDB  DEFAULT CHARSET=latin1 AUTO_INCREMENT=5 ;

--
-- Dumping data for table `users`
--

INSERT INTO `users` (`id`, `username`, `email`, `password`, `picture`, `phone`, `cnic`, `role`, `created_at`) VALUES
(3, 'safeer', 'safeer@gmail.com', 'scrypt:32768:8:1$D7p7CMmdcs6dUCCs$e68d8ef48c4bb7cb85d6e1670ae69ed53340610570c7b7c6b4efad00ad3a7964017eef80ce945d11f38286d24a5470938099142b4e0aebadc064ff67024ab716', NULL, '123', '123', 'user', '2026-05-13 20:10:34'),
(4, 'admin', 'admin@gmail.com', 'scrypt:32768:8:1$bDY4nGNOAQ77KyOO$4233d83b0c30b2cc14834fb4b441016b1f4045b50f881a847bdc73ca58885af18f420cccec5940b985be25eaac184d42f1bda25b2ae6093746620ff6e688df5f', '', '123', '123', 'admin', '2026-05-13 20:11:29');

-- --------------------------------------------------------

--
-- Table structure for table `user_notes`
--

CREATE TABLE IF NOT EXISTS `user_notes` (
  `id` int(11) NOT NULL AUTO_INCREMENT,
  `user_id` int(11) NOT NULL,
  `type` varchar(20) DEFAULT 'text',
  `title` text,
  `content` text,
  `filename` varchar(255) DEFAULT NULL,
  `checklist` text,
  `color` varchar(20) DEFAULT NULL,
  `category` varchar(50) DEFAULT 'misc',
  `pinned` tinyint(1) DEFAULT '0',
  `reminder` datetime DEFAULT NULL,
  `uploaded_at` datetime DEFAULT NULL,
  PRIMARY KEY (`id`)
) ENGINE=InnoDB  DEFAULT CHARSET=latin1 AUTO_INCREMENT=3 ;

--
-- Dumping data for table `user_notes`
--

INSERT INTO `user_notes` (`id`, `user_id`, `type`, `title`, `content`, `filename`, `checklist`, `color`, `category`, `pinned`, `reminder`, `uploaded_at`) VALUES
(1, 3, 'text', 'hey bro ', 'hy blud ', NULL, NULL, NULL, 'study', 0, NULL, '2026-05-14 01:11:10'),
(2, 3, 'text', '', '', NULL, NULL, NULL, 'misc', 0, NULL, '2026-06-29 16:00:44');

/*!40101 SET CHARACTER_SET_CLIENT=@OLD_CHARACTER_SET_CLIENT */;
/*!40101 SET CHARACTER_SET_RESULTS=@OLD_CHARACTER_SET_RESULTS */;
/*!40101 SET COLLATION_CONNECTION=@OLD_COLLATION_CONNECTION */;
