// frontend/src/pages/catalog/ProductAttributeDetailPage.tsx

import { useParams } from "react-router-dom";
import { useTenantSlug } from "@/hooks/tenants";
import { useProductAttributes, useProductAttributeValues } from "@/hooks/catalog";
import { AttributeValueList } from "@/components/catalog/attributes";

export const ProductAttributeDetailPage = () => {
    const tenantSlug = useTenantSlug() || "";
    const { attributeId } = useParams<{ attributeId: string }>();

    const { items: attributes } = useProductAttributes(tenantSlug);
    const attribute = attributes.find(a => a.id === attributeId);

    // Assuming hook exists for values
    const { items: values, loading } = useProductAttributeValues(tenantSlug, { attribute: attributeId });

    if (!attribute) return <main className="cat-page-container">Attribute not found.</main>;

    return (
        <main className="cat-page-container">
            <header className="cat-page-header">
                <div>
                    <h1 className="cat-page-title">{attribute.name}</h1>
                    <p className="cat-text-secondary">Code: {attribute.code} | Type: {attribute.value_type}</p>
                </div>
            </header>

            <div className="cat-detail-grid">
                <div className="cat-detail-main">
                    <section className="cat-detail-section">
                        <h3 className="cat-section-title">Values in use</h3>
                        {loading ? <div>Loading...</div> : (
                            <AttributeValueList
                                values={values}
                                onDelete={() => { }} // Handle delete
                            />
                        )}
                    </section>
                </div>
            </div>
        </main>
    );
};

export default ProductAttributeDetailPage;