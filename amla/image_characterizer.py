"""
Image Dataset Characterizer - Extract meta-features from image datasets
Supports: Metadata, Hand-Crafted Features, CNN-Based Features
"""

import numpy as np
import pandas as pd
from pathlib import Path
from PIL import Image
import warnings
warnings.filterwarnings('ignore')


class ImageCharacterizer:
    """Extract meta-features from image datasets for meta-learning"""
    
    def __init__(self):
        self.features = {}
        self.image_paths = []
        
    def extract_metadata_features(self, image_paths, max_samples=100):
        """
        Extract metadata features from images:
        - Image dimensions (width, height, aspect ratio)
        - Color channels, file size, format
        - Statistical properties
        """
        features = {
            'mean_width': [],
            'mean_height': [],
            'mean_aspect_ratio': [],
            'mean_channels': [],
            'mean_file_size_mb': [],
            'file_format_diversity': 0,
            'total_images': len(image_paths)
        }
        
        formats = {}
        sample_size = min(len(image_paths), max_samples)
        
        for i, img_path in enumerate(image_paths[:sample_size]):
            try:
                img = Image.open(img_path)
                width, height = img.size
                channels = len(img.getbands())
                file_size = Path(img_path).stat().st_size / (1024 * 1024)  # MB
                img_format = img.format or 'unknown'
                
                features['mean_width'].append(width)
                features['mean_height'].append(height)
                features['mean_aspect_ratio'].append(width / height if height > 0 else 1)
                features['mean_channels'].append(channels)
                features['mean_file_size_mb'].append(file_size)
                
                formats[img_format] = formats.get(img_format, 0) + 1
            except:
                continue
        
        # Aggregate metadata
        metadata = {
            'meta_mean_width': np.mean(features['mean_width']) if features['mean_width'] else 0,
            'meta_mean_height': np.mean(features['mean_height']) if features['mean_height'] else 0,
            'meta_std_width': np.std(features['mean_width']) if len(features['mean_width']) > 1 else 0,
            'meta_std_height': np.std(features['mean_height']) if len(features['mean_height']) > 1 else 0,
            'meta_mean_aspect_ratio': np.mean(features['mean_aspect_ratio']) if features['mean_aspect_ratio'] else 0,
            'meta_mean_channels': np.mean(features['mean_channels']) if features['mean_channels'] else 3,
            'meta_mean_file_size_mb': np.mean(features['mean_file_size_mb']) if features['mean_file_size_mb'] else 0,
            'meta_std_file_size_mb': np.std(features['mean_file_size_mb']) if len(features['mean_file_size_mb']) > 1 else 0,
            'meta_format_diversity': len(formats),
            'meta_total_images': features['total_images']
        }
        
        return metadata
    
    def extract_handcrafted_features(self, image_paths, max_samples=100):
        """
        Extract hand-crafted image features:
        - Brightness (mean, std)
        - Contrast
        - Edge density (Canny)
        - Entropy (texture)
        - Color distribution
        """
        try:
            from PIL import ImageFilter, ImageStat
            from scipy import ndimage
        except ImportError:
            return self._get_default_handcrafted()
        
        features = {
            'brightness_mean': [],
            'brightness_std': [],
            'contrast_mean': [],
            'edge_density': [],
            'entropy_mean': [],
            'color_variance': []
        }
        
        sample_size = min(len(image_paths), max_samples)
        
        for i, img_path in enumerate(image_paths[:sample_size]):
            try:
                img = Image.open(img_path).convert('RGB')
                img_array = np.array(img)
                
                # Brightness
                brightness = np.mean(img_array)
                features['brightness_mean'].append(brightness)
                features['brightness_std'].append(np.std(img_array))
                
                # Contrast
                contrast = np.std(img_array)
                features['contrast_mean'].append(contrast)
                
                # Edge density
                gray = Image.open(img_path).convert('L')
                gray_array = np.array(gray)
                edges = ndimage.sobel(gray_array)
                edge_density = np.mean(edges > 0.1)
                features['edge_density'].append(edge_density)
                
                # Entropy (texture complexity)
                entropy = -np.sum(np.bincount(gray_array.flatten()) / gray_array.size * 
                                np.log2(np.bincount(gray_array.flatten()) / gray_array.size + 1e-10))
                features['entropy_mean'].append(entropy)
                
                # Color variance
                color_var = np.mean(np.var(img_array, axis=(0, 1)))
                features['color_variance'].append(color_var)
            except:
                continue
        
        handcrafted = {
            'hc_brightness_mean': np.mean(features['brightness_mean']) if features['brightness_mean'] else 128,
            'hc_brightness_std': np.mean(features['brightness_std']) if features['brightness_std'] else 50,
            'hc_contrast_mean': np.mean(features['contrast_mean']) if features['contrast_mean'] else 50,
            'hc_edge_density': np.mean(features['edge_density']) if features['edge_density'] else 0.1,
            'hc_entropy_mean': np.mean(features['entropy_mean']) if features['entropy_mean'] else 4,
            'hc_color_variance': np.mean(features['color_variance']) if features['color_variance'] else 30,
            'hc_brightness_variance': np.std(features['brightness_mean']) if len(features['brightness_mean']) > 1 else 0,
            'hc_edge_density_std': np.std(features['edge_density']) if len(features['edge_density']) > 1 else 0,
        }
        
        return handcrafted
    
    def extract_cnn_features(self, image_paths, model_name='resnet50', max_samples=50):
        """
        Extract CNN-based features using pre-trained models
        Models: resnet50, vgg16, inceptionv3
        """
        try:
            from tensorflow.keras.applications import ResNet50, VGG16, InceptionV3
            from tensorflow.keras.preprocessing import image as keras_image
            from tensorflow.keras.applications.resnet50 import preprocess_input as resnet_preprocess
            from sklearn.decomposition import PCA
        except ImportError:
            return self._get_default_cnn()
        
        try:
            # Load model
            if model_name.lower() == 'resnet50':
                model = ResNet50(weights='imagenet', include_top=False, pooling='avg')
            elif model_name.lower() == 'vgg16':
                model = VGG16(weights='imagenet', include_top=False, pooling='avg')
            else:
                model = ResNet50(weights='imagenet', include_top=False, pooling='avg')
            
            features_list = []
            sample_size = min(len(image_paths), max_samples)
            
            for img_path in image_paths[:sample_size]:
                try:
                    img = keras_image.load_img(img_path, target_size=(224, 224))
                    img_array = keras_image.img_to_array(img)
                    img_array = np.expand_dims(img_array, axis=0)
                    img_array = resnet_preprocess(img_array)
                    
                    features = model.predict(img_array, verbose=0)[0]
                    features_list.append(features)
                except:
                    continue
            
            if not features_list:
                return self._get_default_cnn()
            
            # Aggregate CNN features
            features_array = np.array(features_list)
            
            # Use PCA to reduce to top 10 components
            if len(features_array) > 10:
                pca = PCA(n_components=min(10, len(features_array)))
                reduced = pca.fit_transform(features_array)
            else:
                reduced = features_array
            
            cnn_features = {}
            for i in range(min(10, reduced.shape[1])):
                cnn_features[f'cnn_component_{i}_mean'] = np.mean(reduced[:, i])
                cnn_features[f'cnn_component_{i}_std'] = np.std(reduced[:, i])
            
            cnn_features['cnn_explained_variance'] = np.sum(pca.explained_variance_ratio_) if 'pca' in locals() else 0.95
            
            return cnn_features
        
        except Exception as e:
            return self._get_default_cnn()
    
    def _get_default_handcrafted(self):
        """Return default hand-crafted features when extraction fails"""
        return {
            'hc_brightness_mean': 128,
            'hc_brightness_std': 50,
            'hc_contrast_mean': 50,
            'hc_edge_density': 0.1,
            'hc_entropy_mean': 4,
            'hc_color_variance': 30,
            'hc_brightness_variance': 20,
            'hc_edge_density_std': 0.05,
        }
    
    def _get_default_cnn(self):
        """Return default CNN features when extraction fails"""
        return {f'cnn_component_{i}_mean': 0.5 for i in range(10)} | \
               {f'cnn_component_{i}_std': 0.1 for i in range(10)} | \
               {'cnn_explained_variance': 0.95}
    
    def extract_all_features(self, image_paths, enable_cnn=True):
        """
        Extract all image meta-features:
        1. Metadata (10 features)
        2. Hand-Crafted (8 features)
        3. CNN-Based (20 features) - optional
        
        Total: ~38 features
        """
        self.image_paths = image_paths
        
        metadata = self.extract_metadata_features(image_paths)
        handcrafted = self.extract_handcrafted_features(image_paths)
        cnn = self.extract_cnn_features(image_paths) if enable_cnn else {}
        
        # Combine all features
        all_features = {**metadata, **handcrafted, **cnn}
        self.features = all_features
        
        return all_features
    
    def get_feature_vector(self, normalize=True):
        """Return feature vector as numpy array"""
        if not self.features:
            return np.zeros(38)
        
        vector = np.array(list(self.features.values()))
        
        if normalize:
            from sklearn.preprocessing import StandardScaler
            scaler = StandardScaler()
            vector = scaler.fit_transform(vector.reshape(-1, 1)).flatten()
        
        return vector
    
    def to_dataframe(self):
        """Return features as pandas DataFrame"""
        return pd.DataFrame([self.features])
